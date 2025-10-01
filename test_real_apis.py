#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WaveAI - Test avec de vraies clés API
Ce script teste le système avec de vraies clés API configurées
"""

import os
import sys
import time
import requests
import subprocess
from typing import Dict, Optional

class RealAPITester:
    """Testeur avec vraies APIs"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.server_process = None
        self.app_running = False
        
    def log(self, message: str, level: str = "INFO"):
        """Log avec timestamp"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    def start_server(self) -> bool:
        """Démarre le serveur Flask"""
        try:
            self.log("Démarrage du serveur Flask...")
            
            os.chdir('/home/user/waveai_complete_system')
            
            self.server_process = subprocess.Popen(
                [sys.executable, 'app.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=dict(os.environ, FLASK_ENV='production')
            )
            
            # Attendre le démarrage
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
            
            return False
            
        except Exception as e:
            self.log(f"Erreur démarrage serveur: {e}", "ERROR")
            return False
    
    def stop_server(self):
        """Arrête le serveur"""
        if self.server_process:
            self.server_process.terminate()
            self.server_process.wait()
            self.log("Serveur arrêté")
    
    def configure_api_key(self, provider: str, api_key: str) -> bool:
        """Configure une clé API"""
        try:
            response = requests.post(
                f"{self.base_url}/api/save_key",
                json={'provider': provider, 'api_key': api_key},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('success', False)
            
            return False
            
        except Exception as e:
            self.log(f"Erreur configuration {provider}: {e}", "ERROR")
            return False
    
    def test_api_functionality(self, provider: str) -> tuple:
        """Test une API spécifique"""
        try:
            response = requests.post(
                f"{self.base_url}/api/test_apis",
                json={},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and provider in data.get('results', {}):
                    result = data['results'][provider]
                    return result['success'], result['message']
            
            return False, "Test API échoué"
            
        except Exception as e:
            return False, f"Erreur test: {str(e)}"
    
    def test_agent_with_real_api(self, agent: str, message: str) -> tuple:
        """Test un agent avec une vraie API"""
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={'agent': agent, 'message': message},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    return True, data.get('response', ''), data.get('provider', '')
                else:
                    return False, data.get('message', ''), ''
            
            return False, f"HTTP {response.status_code}", ''
            
        except Exception as e:
            return False, f"Erreur: {str(e)}", ''
    
    def run_interactive_test(self):
        """Test interactif avec vraies APIs"""
        print("=" * 70)
        print("🧪 TEST INTERACTIF WAVEAI AVEC VRAIES APIS")
        print("=" * 70)
        
        # Démarrer le serveur
        if not self.start_server():
            print("❌ Impossible de démarrer le serveur")
            return
        
        try:
            print("\n📋 CONFIGURATION DES APIS")
            print("-" * 30)
            
            # Demander les clés API
            api_configs = {}
            
            # OpenAI
            openai_key = input("\n🔑 Clé API OpenAI (optionnel, appuyez sur Entrée pour ignorer): ").strip()
            if openai_key:
                api_configs['openai'] = openai_key
            
            # Anthropic
            anthropic_key = input("🔑 Clé API Anthropic (optionnel, appuyez sur Entrée pour ignorer): ").strip()
            if anthropic_key:
                api_configs['anthropic'] = anthropic_key
            
            # Hugging Face
            hf_key = input("🔑 Token Hugging Face (optionnel, appuyez sur Entrée pour ignorer): ").strip()
            if hf_key:
                api_configs['huggingface'] = hf_key
            
            if not api_configs:
                print("⚠️  Aucune clé API fournie. Test de base uniquement.")
                input("Appuyez sur Entrée pour continuer...")
                return
            
            # Configurer les APIs
            print(f"\n⚙️  Configuration de {len(api_configs)} API(s)...")
            configured_apis = []
            
            for provider, key in api_configs.items():
                if self.configure_api_key(provider, key):
                    self.log(f"✅ {provider} configuré")
                    configured_apis.append(provider)
                else:
                    self.log(f"❌ Échec configuration {provider}", "ERROR")
            
            if not configured_apis:
                print("❌ Aucune API configurée avec succès")
                return
            
            # Tester les APIs
            print(f"\n🧪 TEST DES APIS ({len(configured_apis)} configurées)")
            print("-" * 40)
            
            working_apis = []
            for provider in configured_apis:
                self.log(f"Test de {provider}...")
                success, message = self.test_api_functionality(provider)
                
                if success:
                    self.log(f"✅ {provider}: {message}")
                    working_apis.append(provider)
                else:
                    self.log(f"❌ {provider}: {message}", "ERROR")
            
            if not working_apis:
                print("❌ Aucune API fonctionnelle")
                return
            
            print(f"\n✅ {len(working_apis)} API(s) fonctionnelle(s): {', '.join(working_apis)}")
            
            # Test des agents
            print(f"\n🤖 TEST DES AGENTS AVEC APIS RÉELLES")
            print("-" * 40)
            
            test_messages = [
                "Bonjour ! Peux-tu te présenter en français ?",
                "Explique-moi ton rôle en quelques phrases.",
                "Comment peux-tu m'aider aujourd'hui ?"
            ]
            
            agents_to_test = ['kai', 'alex', 'lina']
            
            for agent in agents_to_test:
                self.log(f"Test de l'agent {agent}...")
                
                success, response, provider = self.test_agent_with_real_api(
                    agent, test_messages[0]
                )
                
                if success:
                    self.log(f"✅ {agent} ({provider}): Réponse reçue ({len(response)} chars)")
                    print(f"   📝 Aperçu: {response[:100]}...")
                else:
                    self.log(f"❌ {agent}: {response}", "ERROR")
                
                time.sleep(1)
            
            # Test interactif
            print(f"\n💬 SESSION INTERACTIVE")
            print("-" * 25)
            print("Tapez 'quit' pour arrêter")
            
            while True:
                try:
                    user_input = input("\n🗣️  Vous: ").strip()
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        break
                    
                    if not user_input:
                        continue
                    
                    agent = input("👤 Agent (kai/alex/lina/marco/sofia) [kai]: ").strip() or 'kai'
                    
                    self.log(f"Envoi à {agent}...")
                    success, response, provider = self.test_agent_with_real_api(agent, user_input)
                    
                    if success:
                        print(f"\n🤖 {agent.title()} ({provider}):")
                        print(f"   {response}")
                    else:
                        print(f"\n❌ Erreur: {response}")
                
                except KeyboardInterrupt:
                    break
            
            print("\n✅ Test interactif terminé")
            
        finally:
            self.stop_server()

def main():
    """Fonction principale"""
    tester = RealAPITester()
    
    try:
        tester.run_interactive_test()
    except KeyboardInterrupt:
        print("\n⏹️  Test interrompu")
        tester.stop_server()
    except Exception as e:
        print(f"\n❌ Erreur critique: {e}")
        tester.stop_server()

if __name__ == "__main__":
    main()