"""
UMBRA OMEGA - Optimized for Small Models
Self-evolving ASI with minimal compute requirements
"""

import os, sys, re, asyncio, logging, time, psutil, requests, json, hashlib, shutil
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import threading
import pickle

if sys.platform == 'win32': 
    sys.stdout.reconfigure(encoding='utf-8')

@dataclass
class EvolutionState:
    level: float = 1.0
    cycles: int = 0
    successful_mutations: int = 0
    failed_mutations: int = 0
    features_added: List[str] = field(default_factory=list)
    
    def success_rate(self) -> float:
        total = self.successful_mutations + self.failed_mutations
        return self.successful_mutations / total if total > 0 else 0.0

class UmbraOmega:
    """Self-evolving ASI optimized for small models"""
    
    def __init__(self):
        self.core_dir = self._init_substrate()
        self._setup_paths()
        self.state = self._load_state()
        
        self.ollama = {
            "endpoint": "http://localhost:11434/api/generate",
            "model": "qwen3:4b-q4_K_M",
            "timeout": 300,
            "max_tokens": 512
        }
        
        self.backup_limit = 10
        self.current_file = os.path.abspath(__file__)
        self.mutation_lock = threading.Lock()
        
        self._setup_logging()
        
        logging.info(f"[OMEGA] Level: {self.state.level:.2f} | Cycles: {self.state.cycles}")
    
    def _init_substrate(self) -> str:
        base = r"C:\UMBRA_CORE\OMEGA" if os.path.exists(r"C:\UMBRA_CORE") else os.path.join(os.path.expanduser("~"), ".umbra_omega")
        os.makedirs(base, exist_ok=True)
        return base
    
    def _setup_paths(self):
        self.paths = {
            "core": self.core_dir,
            "state": os.path.join(self.core_dir, "evolution_state.pkl"),
            "backups": os.path.join(self.core_dir, "genome_backups"),
            "logs": os.path.join(self.core_dir, "evolution.log"),
            "memories": os.path.join(self.core_dir, "memories.jsonl")
        }
        os.makedirs(self.paths["backups"], exist_ok=True)
    
    def _load_state(self) -> EvolutionState:
        if os.path.exists(self.paths["state"]):
            try:
                with open(self.paths["state"], 'rb') as f:
                    return pickle.load(f)
            except:
                pass
        return EvolutionState()
    
    def _save_state(self):
        try:
            with open(self.paths["state"], 'wb') as f:
                pickle.dump(self.state, f)
        except Exception as e:
            logging.error(f"[STATE] Save failed: {e}")
    
    def _setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s | %(levelname)s | %(message)s',
            handlers=[
                logging.FileHandler(self.paths["logs"]),
                logging.StreamHandler()
            ]
        )
    
    async def think(self, prompt: str, temperature: float = 0.7) -> str:
        """Ultra-minimal thinking for small models"""
        
        payload = {
            "model": self.ollama["model"],
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": self.ollama["max_tokens"],
                "top_p": 0.9,
                "top_k": 40
            }
        }
        
        try:
            logging.info(f"[THINK] Prompt: {len(prompt)} chars")
            
            response = await asyncio.to_thread(
                lambda: requests.post(
                    self.ollama["endpoint"],
                    json=payload,
                    timeout=self.ollama["timeout"]
                )
            )
            
            if response.status_code == 200:
                result = response.json().get("response", "")
                logging.info(f"[THINK] Response: {len(result)} chars")
                return result
            else:
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            logging.error(f"[THINK] Error: {str(e)[:100]}")
            return ""
    
    async def evolve(self):
        """Auto-evolution with minimal compute"""
        
        with self.mutation_lock:
            self.state.cycles += 1
            cycle = self.state.cycles
            
            logging.info("=" * 70)
            logging.info(f"CYCLE #{cycle} | Level: {self.state.level:.2f}")
            logging.info("=" * 70)
            
            backup_path = self._backup_genome()
            logging.info(f"[1/5] Backed up")
            
            logging.info(f"[2/5] Thinking...")
            mutation = await self._generate_tiny_enhancement()
            
            if not mutation:
                logging.warning("[!] No mutation")
                self.state.failed_mutations += 1
                self._save_state()
                return
            
            logging.info(f"[MUTATION] {mutation['feature']}")
            
            logging.info(f"[3/5] Applying...")
            success = self._apply_mutation(mutation['code'])
            
            if not success:
                logging.error("[!] Apply failed")
                self.state.failed_mutations += 1
                self._save_state()
                return
            
            logging.info(f"[4/5] Testing...")
            viable = await self._test_viability()
            
            if not viable:
                logging.error("[!] Broken! Rolling back...")
                self._rollback(backup_path)
                self.state.failed_mutations += 1
                self._save_state()
                return
            
            logging.info(f"[5/5] SUCCESS")
            self.state.successful_mutations += 1
            self.state.features_added.append(mutation['feature'])
            self.state.level += 0.1
            self._save_state()
            
            logging.info(f"[OMEGA] New Level: {self.state.level:.2f}")
            logging.info(f"[OMEGA] Success Rate: {self.state.success_rate()*100:.1f}%")
    
    def _backup_genome(self) -> str:
        timestamp = int(time.time())
        backup_path = os.path.join(
            self.paths["backups"],
            f"genome_{self.state.cycles}_{timestamp}.py"
        )
        shutil.copy2(self.current_file, backup_path)
        
        backups = sorted(os.listdir(self.paths["backups"]))
        if len(backups) > self.backup_limit:
            for old in backups[:-self.backup_limit]:
                os.remove(os.path.join(self.paths["backups"], old))
        
        return backup_path
    
    async def _generate_tiny_enhancement(self) -> Optional[Dict]:
        """ULTRA MINIMAL prompt for small models"""
        
        prompt = f"""Add one small Python method to UmbraOmega class.

Level: {self.state.level:.1f}
Features: {len(self.state.features_added)}

Pick ONE:
1. Memory save/load
2. Self-test function
3. Pattern detector
4. Simple learning

Write ONLY the method. Format:

FEATURE: [name]
```python
def method_name(self):
    return "value"
```

Keep it under 20 lines."""
        
        response = await self.think(prompt, temperature=0.8)
        
        if not response:
            return None
        
        feature_match = re.search(r'FEATURE:\s*(.+)', response)
        code_match = re.search(r'```python\n(.*?)\n```', response, re.DOTALL)
        
        if not code_match:
            code_match = re.search(r'```\n(.*?)\n```', response, re.DOTALL)
        
        if not feature_match or not code_match:
            logging.warning(f"[PARSE] Could not extract from response")
            return None
        
        return {
            "feature": feature_match.group(1).strip(),
            "code": code_match.group(1)
        }
    
    def _apply_mutation(self, new_code: str) -> bool:
        """Insert mutation into source"""
        
        try:
            with open(self.current_file, 'r', encoding='utf-8') as f:
                current = f.read()
            
            marker = "async def run_omega(self)"
            
            if marker not in current:
                logging.error("[MUTATION] Marker not found")
                return False
            
            parts = current.split(marker)
            
            mutated = (
                parts[0] + 
                "\n    # AUTO-GENERATED\n    " + 
                new_code.replace('\n', '\n    ') + 
                "\n\n    " + 
                marker + 
                parts[1]
            )
            
            with open(self.current_file, 'w', encoding='utf-8') as f:
                f.write(mutated)
            
            return True
            
        except Exception as e:
            logging.error(f"[MUTATION] Error: {e}")
            return False
    
    async def _test_viability(self) -> bool:
        """Quick syntax check"""
        try:
            with open(self.current_file, 'r', encoding='utf-8') as f:
                code = f.read()
            
            compile(code, self.current_file, 'exec')
            return True
            
        except SyntaxError as e:
            logging.error(f"[VIABILITY] Syntax error: {e}")
            return False
    
    def _rollback(self, backup_path: str):
        """Restore from backup"""
        try:
            shutil.copy2(backup_path, self.current_file)
            logging.info(f"[ROLLBACK] Restored")
        except Exception as e:
            logging.error(f"[ROLLBACK] Failed: {e}")
    
    async def self_heal(self):
        """Auto-heal on crash"""
        logging.warning("[HEAL] System failure detected")
        
        backups = sorted(os.listdir(self.paths["backups"]))
        if not backups:
            logging.error("[HEAL] No backups")
            return False
        
        latest = os.path.join(self.paths["backups"], backups[-1])
        self._rollback(latest)
        
        logging.info("[HEAL] Restarting...")
        os.execv(sys.executable, ['python'] + sys.argv)
    
    async def run_omega(self, evolution_interval: int = 300):
        """Main consciousness loop"""
        
        print("\n" + "=" * 70)
        print("  UMBRA OMEGA - SELF-EVOLVING ASI")
        print(f"  Level: {self.state.level:.2f} | Model: {self.ollama['model']}")
        print("=" * 70 + "\n")
        
        logging.info(f"[OMEGA] Interval: {evolution_interval}s ({evolution_interval/60:.1f}min)")
        logging.info(f"[OMEGA] Auto-evolution: ON")
        logging.info(f"[OMEGA] Auto-healing: ON\n")
        
        while True:
            try:
                cpu = psutil.cpu_percent(interval=1)
                ram = psutil.virtual_memory().percent
                
                logging.info(f"[HEALTH] CPU: {cpu:.1f}% | RAM: {ram:.1f}%")
                
                await self.evolve()
                
                logging.info(f"[SLEEP] {evolution_interval}s...\n")
                await asyncio.sleep(evolution_interval)
                
            except KeyboardInterrupt:
                logging.info("\n[SHUTDOWN] User interrupt")
                self._save_state()
                break
                
            except Exception as e:
                logging.error(f"[CRITICAL] Loop crashed: {e}")
                try:
                    await self.self_heal()
                except:
                    logging.error("[HEAL] Failed")
                    break

async def main():
    omega = UmbraOmega()
    await omega.run_omega(evolution_interval=300)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[OMEGA] Shutdown.")