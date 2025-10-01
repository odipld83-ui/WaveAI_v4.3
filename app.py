#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WaveAI - Système d'Agents IA avec Tests Complets
Version: FINAL TESTED
"""

import os
import sqlite3
import json
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import openai
import anthropic
import requests
from functools import wraps

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'waveai-secret-key-2024')

# Configuration de la base de données
DATABASE_PATH = 'waveai.db'

class APIManager:
    """Gestionnaire centralisé des APIs avec persistance et tests"""
    
    def __init__(self):
        self.init_database()
        self.test_results = {}
    
    def init_database(self):
        """Initialise la base de données SQLite"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            # Table pour les clés API
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS api_keys (
                    id INTEGER PRIMARY KEY,
                    provider TEXT UNIQUE NOT NULL,
                    api_key TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_tested TIMESTAMP,
                    test_status TEXT DEFAULT 'untested'
                )
            ''')
            
            # Table pour les logs de tests
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_logs (
                    id INTEGER PRIMARY KEY,
                    provider TEXT NOT NULL,
                    test_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    response_data TEXT,
                    error_message TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Base de données initialisée avec succès")
            
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de la base de données: {e}")
            raise
    
    def save_api_key(self, provider, api_key):
        """Sauvegarde une clé API dans la base de données"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO api_keys (provider, api_key, is_active)
                VALUES (?, ?, 1)
            ''', (provider, api_key))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Clé API sauvegardée pour {provider}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde de la clé {provider}: {e}")
            return False
    
    def get_api_key(self, provider):
        """Récupère une clé API depuis la base de données"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT api_key FROM api_keys 
                WHERE provider = ? AND is_active = 1
            ''', (provider,))
            
            result = cursor.fetchone()
            conn.close()
            
            return result[0] if result else None
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de la clé {provider}: {e}")
            return None
    
    def get_all_api_keys(self):
        """Récupère toutes les clés API actives"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT provider, api_key, test_status, last_tested 
                FROM api_keys 
                WHERE is_active = 1
            ''')
            
            results = cursor.fetchall()
            conn.close()
            
            keys = {}
            for row in results:
                keys[row[0]] = {
                    'key': row[1],
                    'status': row[2],
                    'last_tested': row[3]
                }
            
            return keys
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des clés: {e}")
            return {}
    
    def log_test_result(self, provider, test_type, status, response_data=None, error_message=None):
        """Enregistre le résultat d'un test d'API"""
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO test_logs (provider, test_type, status, response_data, error_message)
                VALUES (?, ?, ?, ?, ?)
            ''', (provider, test_type, status, json.dumps(response_data) if response_data else None, error_message))
            
            # Mettre à jour le statut dans api_keys
            cursor.execute('''
                UPDATE api_keys 
                SET test_status = ?, last_tested = CURRENT_TIMESTAMP
                WHERE provider = ?
            ''', (status, provider))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Erreur lors de l'enregistrement du test {provider}: {e}")
    
    def test_openai_api(self, api_key):
        """Test complet de l'API OpenAI"""
        try:
            client = openai.OpenAI(api_key=api_key)
            
            # Test 1: Liste des modèles
            models = client.models.list()
            if not models.data:
                raise Exception("Aucun modèle disponible")
            
            # Test 2: Completion simple
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Test de connexion WaveAI"}],
                max_tokens=50
            )
            
            if not response.choices or not response.choices[0].message.content:
                raise Exception("Réponse vide de l'API")
            
            test_data = {
                'models_count': len(models.data),
                'test_response': response.choices[0].message.content[:100],
                'usage': response.usage.dict() if response.usage else None
            }
            
            self.log_test_result('openai', 'complete', 'success', test_data)
            return True, "OpenAI API fonctionnelle", test_data
            
        except Exception as e:
            error_msg = str(e)
            self.log_test_result('openai', 'complete', 'error', error_message=error_msg)
            return False, error_msg, None
    
    def test_anthropic_api(self, api_key):
        """Test complet de l'API Anthropic"""
        try:
            client = anthropic.Anthropic(api_key=api_key)
            
            # Test de completion
            response = client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=100,
                messages=[{"role": "user", "content": "Test de connexion WaveAI"}]
            )
            
            if not response.content or not response.content[0].text:
                raise Exception("Réponse vide de l'API")
            
            test_data = {
                'model': response.model,
                'test_response': response.content[0].text[:100],
                'usage': {
                    'input_tokens': response.usage.input_tokens,
                    'output_tokens': response.usage.output_tokens
                }
            }
            
            self.log_test_result('anthropic', 'complete', 'success', test_data)
            return True, "Anthropic API fonctionnelle", test_data
            
        except Exception as e:
            error_msg = str(e)
            self.log_test_result('anthropic', 'complete', 'error', error_message=error_msg)
            return False, error_msg, None
    
    def test_huggingface_api(self, api_key):
        """Test complet de l'API Hugging Face"""
        try:
            headers = {"Authorization": f"Bearer {api_key}"}
            
            # Test avec Llama 2
            api_url = "https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf"
            payload = {
                "inputs": "Test de connexion WaveAI",
                "parameters": {"max_new_tokens": 50}
            }
            
            response = requests.post(api_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code != 200:
                raise Exception(f"Erreur HTTP {response.status_code}: {response.text}")
            
            result = response.json()
            
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get('generated_text', '')
            elif isinstance(result, dict) and 'generated_text' in result:
                generated_text = result['generated_text']
            else:
                raise Exception(f"Format de réponse inattendu: {result}")
            
            test_data = {
                'model': 'meta-llama/Llama-2-7b-chat-hf',
                'test_response': generated_text[:100],
                'response_type': type(result).__name__
            }
            
            self.log_test_result('huggingface', 'complete', 'success', test_data)
            return True, "Hugging Face API fonctionnelle", test_data
            
        except Exception as e:
            error_msg = str(e)
            self.log_test_result('huggingface', 'complete', 'error', error_message=error_msg)
            return False, error_msg, None
    
    def run_all_tests(self):
        """Exécute tous les tests d'APIs disponibles"""
        results = {}
        api_keys = self.get_all_api_keys()
        
        logger.info(f"Lancement des tests pour {len(api_keys)} APIs")
        
        for provider, key_data in api_keys.items():
            logger.info(f"Test de l'API {provider}")
            
            if provider == 'openai':
                success, message, data = self.test_openai_api(key_data['key'])
            elif provider == 'anthropic':
                success, message, data = self.test_anthropic_api(key_data['key'])
            elif provider == 'huggingface':
                success, message, data = self.test_huggingface_api(key_data['key'])
            else:
                success, message, data = False, f"Provider {provider} non supporté", None
            
            results[provider] = {
                'success': success,
                'message': message,
                'data': data,
                'tested_at': datetime.now().isoformat()
            }
        
        self.test_results = results
        return results

# Instance globale du gestionnaire d'APIs
api_manager = APIManager()

class AIAgent:
    """Agent IA avec intégration API réelle"""
    
    def __init__(self, name, role, personality):
        self.name = name
        self.role = role
        self.personality = personality
    
    def generate_response(self, message, user_context=None):
        """Génère une réponse en utilisant les APIs disponibles"""
        
        # Contexte personnalisé pour l'agent
        system_prompt = f"""Tu es {self.name}, {self.role}.
Personnalité: {self.personality}
Réponds de manière naturelle et personnalisée selon ton rôle.
Message utilisateur: {message}"""
        
        # Essayer OpenAI en premier
        openai_key = api_manager.get_api_key('openai')
        if openai_key:
            try:
                client = openai.OpenAI(api_key=openai_key)
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=300,
                    temperature=0.7
                )
                
                return {
                    'agent': self.name,
                    'response': response.choices[0].message.content,
                    'provider': 'OpenAI GPT-3.5',
                    'success': True
                }
                
            except Exception as e:
                logger.error(f"Erreur OpenAI pour {self.name}: {e}")
        
        # Essayer Anthropic en fallback
        anthropic_key = api_manager.get_api_key('anthropic')
        if anthropic_key:
            try:
                client = anthropic.Anthropic(api_key=anthropic_key)
                response = client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=300,
                    system=system_prompt,
                    messages=[{"role": "user", "content": message}]
                )
                
                return {
                    'agent': self.name,
                    'response': response.content[0].text,
                    'provider': 'Anthropic Claude',
                    'success': True
                }
                
            except Exception as e:
                logger.error(f"Erreur Anthropic pour {self.name}: {e}")
        
        # Essayer Hugging Face en dernier recours
        hf_key = api_manager.get_api_key('huggingface')
        if hf_key:
            try:
                headers = {"Authorization": f"Bearer {hf_key}"}
                api_url = "https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf"
                
                payload = {
                    "inputs": f"{system_prompt}\n\nRéponds:",
                    "parameters": {"max_new_tokens": 200, "temperature": 0.7}
                }
                
                response = requests.post(api_url, headers=headers, json=payload, timeout=30)
                
                if response.status_code == 200:
                    result = response.json()
                    if isinstance(result, list) and len(result) > 0:
                        generated_text = result[0].get('generated_text', '')
                    else:
                        generated_text = result.get('generated_text', '')
                    
                    # Nettoyer la réponse
                    if generated_text.startswith(system_prompt):
                        generated_text = generated_text[len(system_prompt):].strip()
                    
                    return {
                        'agent': self.name,
                        'response': generated_text,
                        'provider': 'Hugging Face Llama',
                        'success': True
                    }
                
            except Exception as e:
                logger.error(f"Erreur Hugging Face pour {self.name}: {e}")
        
        # Aucune API disponible
        return {
            'agent': self.name,
            'response': f"Désolé, aucune API IA n'est configurée pour que je puisse répondre. Veuillez configurer au moins une clé API dans les paramètres.",
            'provider': 'Aucun',
            'success': False
        }

# Création des agents
agents = {
    'alex': AIAgent(
        "Alex", 
        "Assistant productivité et gestion Gmail",
        "Expert en organisation, efficace et méthodique. Spécialisé dans la gestion des emails et l'optimisation du temps."
    ),
    'lina': AIAgent(
        "Lina",
        "Experte LinkedIn et réseautage professionnel", 
        "Professionnelle, stratégique et connectée. Aide à développer votre présence LinkedIn et vos opportunités."
    ),
    'marco': AIAgent(
        "Marco",
        "Spécialiste des réseaux sociaux et marketing",
        "Créatif, tendance et engageant. Expert en contenu viral et stratégies social media."
    ),
    'sofia': AIAgent(
        "Sofia",
        "Organisatrice de calendrier et planification",
        "Précise, organisée et anticipatrice. Optimise votre planning et gère vos rendez-vous."
    ),
    'kai': AIAgent(
        "Kai",
        "Assistant conversationnel général",
        "Amical, curieux et adaptable. Répond à toutes vos questions avec bienveillance."
    )
}

# Routes principales
@app.route('/')
def index():
    """Page d'accueil"""
    return render_template('chat.html')

@app.route('/settings')
def settings():
    """Page de configuration"""
    return render_template('settings.html')

@app.route('/api/save_key', methods=['POST'])
def save_api_key():
    """Sauvegarde une clé API"""
    try:
        data = request.get_json()
        provider = data.get('provider')
        api_key = data.get('api_key')
        
        if not provider or not api_key:
            return jsonify({'success': False, 'message': 'Provider et clé API requis'})
        
        success = api_manager.save_api_key(provider, api_key)
        
        if success:
            return jsonify({'success': True, 'message': f'Clé {provider} sauvegardée'})
        else:
            return jsonify({'success': False, 'message': 'Erreur lors de la sauvegarde'})
            
    except Exception as e:
        logger.error(f"Erreur sauvegarde clé: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/test_apis', methods=['POST'])
def test_apis():
    """Test toutes les APIs configurées"""
    try:
        results = api_manager.run_all_tests()
        
        return jsonify({
            'success': True,
            'results': results,
            'summary': {
                'total': len(results),
                'working': sum(1 for r in results.values() if r['success']),
                'failed': sum(1 for r in results.values() if not r['success'])
            }
        })
        
    except Exception as e:
        logger.error(f"Erreur test APIs: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/get_api_status', methods=['GET'])
def get_api_status():
    """Récupère le statut de toutes les APIs"""
    try:
        api_keys = api_manager.get_all_api_keys()
        
        status = {}
        for provider, key_data in api_keys.items():
            status[provider] = {
                'configured': True,
                'key_preview': key_data['key'][:8] + '...' if len(key_data['key']) > 8 else key_data['key'],
                'status': key_data['status'],
                'last_tested': key_data['last_tested']
            }
        
        return jsonify({
            'success': True,
            'apis': status,
            'total_configured': len(api_keys)
        })
        
    except Exception as e:
        logger.error(f"Erreur statut APIs: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Endpoint de chat avec les agents"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        agent_name = data.get('agent', 'kai').lower()
        
        if not message:
            return jsonify({'success': False, 'message': 'Message vide'})
        
        if agent_name not in agents:
            agent_name = 'kai'
        
        # Générer la réponse avec l'agent
        agent = agents[agent_name]
        response_data = agent.generate_response(message)
        
        return jsonify({
            'success': True,
            'agent': response_data['agent'],
            'response': response_data['response'],
            'provider': response_data['provider'],
            'api_working': response_data['success']
        })
        
    except Exception as e:
        logger.error(f"Erreur chat: {e}")
        return jsonify({
            'success': False, 
            'message': f'Erreur lors du traitement: {str(e)}'
        })

@app.route('/api/test_agent', methods=['POST'])
def test_agent():
    """Test spécifique d'un agent"""
    try:
        data = request.get_json()
        agent_name = data.get('agent', 'kai').lower()
        
        if agent_name not in agents:
            return jsonify({'success': False, 'message': f'Agent {agent_name} non trouvé'})
        
        # Test avec un message standard
        test_message = "Bonjour, peux-tu te présenter et expliquer ton rôle ?"
        agent = agents[agent_name]
        response_data = agent.generate_response(test_message)
        
        return jsonify({
            'success': True,
            'agent': agent_name,
            'test_message': test_message,
            'response': response_data['response'],
            'provider': response_data['provider'],
            'api_working': response_data['success']
        })
        
    except Exception as e:
        logger.error(f"Erreur test agent: {e}")
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    try:
        logger.info("Démarrage de WaveAI...")
        
        # Test de la base de données au démarrage
        api_manager.init_database()
        logger.info("Système initialisé avec succès")
        
        # Démarrer l'application
        port = int(os.environ.get('PORT', 5000))
        app.run(host='0.0.0.0', port=port, debug=False)
        
    except Exception as e:
        logger.error(f"Erreur critique au démarrage: {e}")
        raise