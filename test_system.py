#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WaveAI - Script de Test Complet du Système
Ce script teste automatiquement toutes les fonctionnalités avant déploiement
"""

import os
import sys
import time
import json
import requests
import sqlite3
import subprocess
import threading
from typing import Dict, List, Tuple, Optional

class WaveAITester:
    """Testeur complet pour WaveAI"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.test_results = {}
        self.server_process = None
        self.app_running = False
        
    def log(self, message: str, level: str = "INFO"):
        """Log avec timestamp"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    def start_server(self) -> bool:
        """Démarre le serveur Flask en arrière-plan"""
        try:
            self.log("Démarrage du serveur Flask...")
            
            # Changer vers le répertoire de l'application
            os.chdir('/home/user/waveai_complete_system')
            
            # Démarrer le serveur en subprocess
            self.server_process = subprocess.Popen(
                [sys.executable, 'app.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=dict(os.environ, FLASK_ENV='testing')
            )
            
            # Attendre que le serveur démarre
            for attempt in range(30):
                try:
                    response = requests.get(f"{self.base_url}/", timeout=2)
                    if response.status_code == 200:
                        self.app_running = True
                        self.log("Serveur Flask démarré avec succès")
                        return True
                except:
                    pass
                time.sleep(1)
            
            self.log("Impossible de démarrer le serveur", "ERROR")
            return False
            
        except Exception as e:
            self.log(f"Erreur lors du démarrage du serveur: {e}", "ERROR")
            return False
    
    def stop_server(self):
        """Arrête le serveur Flask"""
        if self.server_process:
            self.server_process.terminate()
            self.server_process.wait()
            self.log("Serveur Flask arrêté")
    
    def test_database_init(self) -> Tuple[bool, str]:
        """Test l'initialisation de la base de données"""
        try:
            self.log("Test de la base de données...")
            
            db_path = '/home/user/waveai_complete_system/waveai.db'
            
            # Supprimer l'ancienne DB si elle existe
            if os.path.exists(db_path):
                os.remove(db_path)
            
            # Importer et initialiser le gestionnaire d'API
            sys.path.insert(0, '/home/user/waveai_complete_system')
            from app import APIManager
            
            api_manager = APIManager()
            
            # Vérifier que les tables sont créées
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            required_tables = ['api_keys', 'test_logs']
            missing_tables = [t for t in required_tables if t not in tables]
            
            if missing_tables:
                return False, f"Tables manquantes: {missing_tables}"
            
            return True, "Base de données initialisée correctement"
            
        except Exception as e:
            return False, f"Erreur base de données: {str(e)}"
    
    def test_api_key_storage(self) -> Tuple[bool, str]:
        """Test la sauvegarde et récupération des clés API"""
        try:
            self.log("Test du stockage des clés API...")
            
            sys.path.insert(0, '/home/user/waveai_complete_system')
            from app import APIManager
            
            api_manager = APIManager()
            
            # Test de sauvegarde
            test_keys = {
                'openai': 'sk-test-openai-key-12345',
                'anthropic': 'sk-ant-test-key-67890',
                'huggingface': 'hf_test_token_abcdef'
            }
            
            for provider, key in test_keys.items():
                success = api_manager.save_api_key(provider, key)
                if not success:
                    return False, f"Échec sauvegarde clé {provider}"
            
            # Test de récupération
            for provider, original_key in test_keys.items():
                retrieved_key = api_manager.get_api_key(provider)
                if retrieved_key != original_key:
                    return False, f"Clé {provider} incorrecte: {retrieved_key} != {original_key}"
            
            # Test de récupération globale
            all_keys = api_manager.get_all_api_keys()
            if len(all_keys) != len(test_keys):
                return False, f"Nombre de clés incorrect: {len(all_keys)} != {len(test_keys)}"
            
            return True, f"Stockage OK - {len(test_keys)} clés testées"
            
        except Exception as e:
            return False, f"Erreur stockage: {str(e)}"
    
    def test_web_interface(self) -> Tuple[bool, str]:
        """Test l'interface web"""
        try:
            self.log("Test de l'interface web...")
            
            if not self.app_running:
                return False, "Serveur non démarré"
            
            # Test page principale
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code != 200:
                return False, f"Page principale inaccessible: {response.status_code}"
            
            if "WaveAI" not in response.text:
                return False, "Contenu page principale incorrect"
            
            # Test page settings
            response = requests.get(f"{self.base_url}/settings", timeout=10)
            if response.status_code != 200:
                return False, f"Page settings inaccessible: {response.status_code}"
            
            if "Configuration" not in response.text:
                return False, "Contenu page settings incorrect"
            
            return True, "Interface web fonctionnelle"
            
        except Exception as e:
            return False, f"Erreur interface: {str(e)}"
    
    def test_api_endpoints(self) -> Tuple[bool, str]:
        """Test les endpoints API"""
        try:
            self.log("Test des endpoints API...")
            
            if not self.app_running:
                return False, "Serveur non démarré"
            
            results = []
            
            # Test sauvegarde clé
            test_data = {
                'provider': 'openai',
                'api_key': 'sk-test-key-for-endpoint-test'
            }
            
            response = requests.post(
                f"{self.base_url}/api/save_key",
                json=test_data,
                timeout=10
            )
            
            if response.status_code != 200:
                return False, f"Endpoint save_key échoué: {response.status_code}"
            
            data = response.json()
            if not data.get('success'):
                return False, f"Sauvegarde clé échouée: {data.get('message')}"
            
            results.append("save_key OK")
            
            # Test statut API
            response = requests.get(f"{self.base_url}/api/get_api_status", timeout=10)
            if response.status_code != 200:
                return False, f"Endpoint get_api_status échoué: {response.status_code}"
            
            data = response.json()
            if not data.get('success'):
                return False, "Récupération statut échouée"
            
            if 'openai' not in data.get('apis', {}):
                return False, "Clé OpenAI non trouvée dans le statut"
            
            results.append("get_api_status OK")
            
            # Test chat (sans vraie API)
            chat_data = {
                'message': 'Test message',
                'agent': 'kai'
            }
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=chat_data,
                timeout=15
            )
            
            if response.status_code != 200:
                return False, f"Endpoint chat échoué: {response.status_code}"
            
            data = response.json()
            if not data.get('success'):
                # C'est normal si aucune vraie API n'est configurée
                if "aucune API IA n'est configurée" in data.get('response', ''):
                    results.append("chat OK (pas d'API)")
                else:
                    return False, f"Chat échoué: {data.get('message')}"
            else:
                results.append("chat OK")
            
            return True, f"Endpoints OK: {', '.join(results)}"
            
        except Exception as e:
            return False, f"Erreur endpoints: {str(e)}"
    
    def test_agents_creation(self) -> Tuple[bool, str]:
        """Test la création et configuration des agents"""
        try:
            self.log("Test de la création des agents...")
            
            sys.path.insert(0, '/home/user/waveai_complete_system')
            from app import agents, AIAgent
            
            # Vérifier que tous les agents sont créés
            expected_agents = ['alex', 'lina', 'marco', 'sofia', 'kai']
            missing_agents = [name for name in expected_agents if name not in agents]
            
            if missing_agents:
                return False, f"Agents manquants: {missing_agents}"
            
            # Vérifier les propriétés des agents
            for name, agent in agents.items():
                if not isinstance(agent, AIAgent):
                    return False, f"Agent {name} mal configuré"
                
                if not agent.name or not agent.role or not agent.personality:
                    return False, f"Agent {name} incomplet"
            
            return True, f"5 agents créés et configurés"
            
        except Exception as e:
            return False, f"Erreur agents: {str(e)}"
    
    def test_api_mock_responses(self) -> Tuple[bool, str]:
        """Test les réponses des agents sans vraies APIs"""
        try:
            self.log("Test des réponses d'agents (mode fallback)...")
            
            if not self.app_running:
                return False, "Serveur non démarré"
            
            test_messages = [
                "Bonjour, comment allez-vous ?",
                "Pouvez-vous m'aider ?",
                "Test de fonctionnement"
            ]
            
            agents_to_test = ['kai', 'alex', 'lina']
            results = []
            
            for agent in agents_to_test:
                for message in test_messages[:1]:  # Un message par agent
                    chat_data = {
                        'message': message,
                        'agent': agent
                    }
                    
                    response = requests.post(
                        f"{self.base_url}/api/chat",
                        json=chat_data,
                        timeout=15
                    )
                    
                    if response.status_code != 200:
                        return False, f"Chat agent {agent} échoué: {response.status_code}"
                    
                    data = response.json()
                    if not data.get('success'):
                        return False, f"Agent {agent} erreur: {data.get('message')}"
                    
                    response_text = data.get('response', '')
                    if len(response_text) < 10:
                        return False, f"Réponse agent {agent} trop courte"
                    
                    results.append(f"{agent}:OK")
            
            return True, f"Agents testés: {', '.join(results)}"
            
        except Exception as e:
            return False, f"Erreur test agents: {str(e)}"
    
    def run_comprehensive_test(self) -> Dict[str, Tuple[bool, str]]:
        """Exécute tous les tests"""
        tests = [
            ("database_init", self.test_database_init),
            ("api_key_storage", self.test_api_key_storage),
            ("agents_creation", self.test_agents_creation),
            ("web_interface", self.test_web_interface),
            ("api_endpoints", self.test_api_endpoints),
            ("agent_responses", self.test_api_mock_responses),
        ]
        
        results = {}
        
        # Démarrer le serveur
        server_started = self.start_server()
        if not server_started:
            return {"server_start": (False, "Impossible de démarrer le serveur")}
        
        try:
            for test_name, test_func in tests:
                self.log(f"Exécution du test: {test_name}")
                try:
                    success, message = test_func()
                    results[test_name] = (success, message)
                    
                    if success:
                        self.log(f"✅ {test_name}: {message}")
                    else:
                        self.log(f"❌ {test_name}: {message}", "ERROR")
                        
                except Exception as e:
                    results[test_name] = (False, f"Exception: {str(e)}")
                    self.log(f"❌ {test_name}: Exception: {str(e)}", "ERROR")
                
                time.sleep(1)  # Pause entre les tests
                
        finally:
            self.stop_server()
        
        return results
    
    def generate_report(self, results: Dict[str, Tuple[bool, str]]) -> str:
        """Génère un rapport de test"""
        total_tests = len(results)
        passed_tests = sum(1 for success, _ in results.values() if success)
        failed_tests = total_tests - passed_tests
        
        report = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                          RAPPORT DE TEST WAVEAI                             ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ Total des tests: {total_tests:2d}                                                    ║
║ Tests réussis:   {passed_tests:2d}                                                    ║
║ Tests échoués:   {failed_tests:2d}                                                    ║
║ Taux de réussite: {(passed_tests/total_tests*100):5.1f}%                                      ║
╠══════════════════════════════════════════════════════════════════════════════╣
"""
        
        for test_name, (success, message) in results.items():
            status = "✅ PASS" if success else "❌ FAIL"
            report += f"║ {status} {test_name:<25} {message[:35]:<35} ║\n"
        
        report += "╚══════════════════════════════════════════════════════════════════════════════╝\n"
        
        if failed_tests == 0:
            report += "\n🎉 TOUS LES TESTS ONT RÉUSSI! Le système est prêt pour le déploiement.\n"
        else:
            report += f"\n⚠️  {failed_tests} test(s) ont échoué. Corrections nécessaires avant déploiement.\n"
        
        return report

def main():
    """Fonction principale"""
    print("WaveAI - Test Complet du Système")
    print("=" * 50)
    
    tester = WaveAITester()
    
    try:
        results = tester.run_comprehensive_test()
        report = tester.generate_report(results)
        
        print(report)
        
        # Sauvegarder le rapport
        with open('/home/user/waveai_complete_system/test_report.txt', 'w', encoding='utf-8') as f:
            f.write(report)
        
        # Retourner le code de sortie approprié
        failed_tests = sum(1 for success, _ in results.values() if not success)
        sys.exit(0 if failed_tests == 0 else 1)
        
    except KeyboardInterrupt:
        print("\nTest interrompu par l'utilisateur")
        tester.stop_server()
        sys.exit(1)
    except Exception as e:
        print(f"Erreur critique lors des tests: {e}")
        tester.stop_server()
        sys.exit(1)

if __name__ == "__main__":
    main()