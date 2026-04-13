import os, json, psutil, requests, subprocess, sys, re, time, chromadb, asyncio, gc, shutil
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from collections import defaultdict, deque
import hashlib
import numpy as np
from typing import List, Dict, Optional, Tuple
import threading
from concurrent.futures import ThreadPoolExecutor
import pickle

# ==========================================
# UMBRA ULTIMATE - MOST ADVANCED VERSION
# Features: RAG, Multi-Model, Active Learning,
# Real-time Adaptation, Knowledge Graph, Auto-Test
# ==========================================

app = FastAPI(title="UMBRA ULTIMATE CORE")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# CONFIG
CORE_DIR = r"C:\UMBRA_CORE\SEED"
SANDBOX_DIR = os.path.join(CORE_DIR, "SANDBOX")
CHROMA_DIR = os.path.join(CORE_DIR, "seed_vector_db")
LEARNING_DIR = os.path.join(CORE_DIR, "LEARNING")
KNOWLEDGE_GRAPH_DIR = os.path.join(CORE_DIR, "KNOWLEDGE_GRAPH")
MODELS_DIR = os.path.join(CORE_DIR, "MODELS")

# Multi-model configuration
AVAILABLE_MODELS = {
    "primary": "dolphin-llama3:8b",
    "code": "qwen2.5-coder:3b",
    "reasoning": "dolphin-llama3:8b",
    "creative": "dolphin-llama3:8b"
}

OLLAMA_URL = "http://localhost:11434/api/generate"
ROOT_KEY = "Adiguna.Sopyan.RootKey"

for d in [SANDBOX_DIR, CHROMA_DIR, LEARNING_DIR, KNOWLEDGE_GRAPH_DIR, MODELS_DIR]:
    if not os.path.exists(d): os.makedirs(d)

# ==========================================
# ENHANCED CHROMA WITH EMBEDDINGS
# ==========================================

try:
    chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
    
    memory_collection = chroma_client.get_or_create_collection(
        name="conversational_memory",
        metadata={"description": "All interactions with embeddings"}
    )
    
    success_collection = chroma_client.get_or_create_collection(
        name="successful_patterns",
        metadata={"description": "High-quality responses"}
    )
    
    failure_collection = chroma_client.get_or_create_collection(
        name="failure_patterns",
        metadata={"description": "Poor responses to avoid"}
    )
    
    learning_collection = chroma_client.get_or_create_collection(
        name="learned_improvements",
        metadata={"description": "Self-discovered patterns"}
    )
    
    code_collection = chroma_client.get_or_create_collection(
        name="code_snippets",
        metadata={"description": "Successful code executions"}
    )
    
    correction_collection = chroma_client.get_or_create_collection(
        name="user_corrections",
        metadata={"description": "User feedback corrections"}
    )
    
    CHROMA_STATUS = "ONLINE"
except: 
    CHROMA_STATUS = "OFFLINE"

# ==========================================
# KNOWLEDGE GRAPH ENGINE
# ==========================================

class KnowledgeGraph:
    """Build and query concept relationships"""
    
    def __init__(self):
        self.graph_file = os.path.join(KNOWLEDGE_GRAPH_DIR, "concept_graph.pkl")
        self.nodes = {}
        self.edges = defaultdict(list)
        self.load_graph()
    
    def load_graph(self):
        if os.path.exists(self.graph_file):
            try:
                with open(self.graph_file, "rb") as f:
                    data = pickle.load(f)
                    self.nodes = data.get("nodes", {})
                    self.edges = data.get("edges", defaultdict(list))
            except: pass
    
    def save_graph(self):
        try:
            with open(self.graph_file, "wb") as f:
                pickle.dump({"nodes": self.nodes, "edges": self.edges}, f)
        except: pass
    
    def extract_concepts(self, text: str) -> List[str]:
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        stopwords = {'this', 'that', 'with', 'from', 'have', 'been', 'will', 'your', 'their', 'what', 'when', 'where'}
        concepts = [w for w in words if w not in stopwords]
        return list(set(concepts))[:10]
    
    def add_interaction(self, prompt: str, response: str, quality: float):
        prompt_concepts = self.extract_concepts(prompt)
        response_concepts = self.extract_concepts(response)
        
        for concept in prompt_concepts + response_concepts:
            if concept not in self.nodes:
                self.nodes[concept] = {"occurrences": 0, "avg_quality": 0, "related": set()}
            self.nodes[concept]["occurrences"] += 1
            self.nodes[concept]["avg_quality"] = (self.nodes[concept]["avg_quality"] * 0.9 + quality * 0.1)
        
        for p_concept in prompt_concepts:
            for r_concept in response_concepts:
                if p_concept != r_concept:
                    self.edges[p_concept].append((r_concept, quality))
                    self.nodes[p_concept]["related"].add(r_concept)
        
        if len(self.nodes) % 50 == 0:
            self.save_graph()
    
    def get_related_concepts(self, concept: str, top_k: int = 5) -> List[Tuple[str, float]]:
        if concept not in self.edges:
            return []
        
        targets = defaultdict(list)
        for target, weight in self.edges[concept]:
            targets[target].append(weight)
        
        avg_weights = [(t, np.mean(w)) for t, w in targets.items()]
        return sorted(avg_weights, key=lambda x: x[1], reverse=True)[:top_k]
    
    def get_context_expansion(self, text: str) -> str:
        concepts = self.extract_concepts(text)
        expansions = []
        
        for concept in concepts[:3]:
            related = self.get_related_concepts(concept, top_k=3)
            if related:
                expansions.append(f"{concept} relates to: {', '.join([r[0] for r in related])}")
        
        return " | ".join(expansions) if expansions else "No graph context"

knowledge_graph = KnowledgeGraph()

# ==========================================
# RAG (RETRIEVAL-AUGMENTED GENERATION)
# ==========================================

class RAGEngine:
    
    @staticmethod
    def retrieve_context(query: str, top_k: int = 3) -> Dict[str, List[str]]:
        if CHROMA_STATUS == "OFFLINE":
            return {"success": [], "code": [], "corrections": []}
        
        context = {"success": [], "code": [], "corrections": []}
        
        try:
            success_results = success_collection.query(query_texts=[query], n_results=top_k)
            if success_results['documents'][0]:
                context["success"] = success_results['documents'][0]
            
            code_results = code_collection.query(query_texts=[query], n_results=top_k)
            if code_results['documents'][0]:
                context["code"] = code_results['documents'][0]
            
            correction_results = correction_collection.query(query_texts=[query], n_results=top_k)
            if correction_results['documents'][0]:
                context["corrections"] = correction_results['documents'][0]
                
        except: pass
        
        return context
    
    @staticmethod
    def format_context(context: Dict[str, List[str]]) -> str:
        formatted = []
        
        if context["success"]:
            formatted.append("Similar successful responses:")
            for i, ex in enumerate(context["success"][:2], 1):
                formatted.append(f"{i}. {ex[:200]}...")
        
        if context["code"]:
            formatted.append("\nRelevant code examples:")
            for i, code in enumerate(context["code"][:2], 1):
                formatted.append(f"{i}. {code[:150]}...")
        
        if context["corrections"]:
            formatted.append("\nUser corrections to consider:")
            for corr in context["corrections"][:1]:
                formatted.append(f"- {corr[:150]}...")
        
        return "\n".join(formatted) if formatted else "No similar context found"

rag_engine = RAGEngine()

# ==========================================
# QUALITY SCORING SYSTEM
# ==========================================

class QualityScorer:
    
    @staticmethod
    async def score_response(prompt: str, response: str, execution_time: float, context: dict = None) -> dict:
        score = {
            "overall": 0,
            "relevance": 0,
            "completeness": 0,
            "execution": 0,
            "clarity": 0,
            "context_usage": 0,
            "timestamp": datetime.now().isoformat()
        }
        
        length_score = min(len(response) / 500, 1.0) if len(response) > 50 else 0.3
        
        prompt_words = set(prompt.lower().split())
        response_words = set(response.lower().split())
        relevance = len(prompt_words & response_words) / max(len(prompt_words), 1)
        score["relevance"] = min(relevance * 2, 1.0)
        
        has_code = "```" in response or "import" in response
        if any(k in prompt.lower() for k in ["cari", "search", "cek", "check", "scan"]):
            score["execution"] = 1.0 if has_code else 0.3
        else:
            score["execution"] = 0.8
        
        has_error = any(err in response.lower() for err in ["error", "failed", "cannot", "unable"])
        score["completeness"] = 0.3 if has_error else 1.0
        
        has_structure = any(marker in response for marker in ["**", "##", "```", "\n\n"])
        score["clarity"] = 1.0 if has_structure else 0.6
        
        if context and any(context.values()):
            context_keywords = set()
            for ctx_list in context.values():
                for ctx in ctx_list:
                    context_keywords.update(ctx.lower().split()[:20])
            
            response_lower = response.lower()
            used_keywords = sum(1 for kw in context_keywords if kw in response_lower and len(kw) > 4)
            score["context_usage"] = min(used_keywords / 10, 1.0)
        else:
            score["context_usage"] = 0.5
        
        time_penalty = max(0, 1.0 - (execution_time / 30))
        
        score["overall"] = (
            score["relevance"] * 0.20 +
            score["completeness"] * 0.25 +
            score["execution"] * 0.20 +
            score["clarity"] * 0.10 +
            score["context_usage"] * 0.15 +
            time_penalty * 0.10
        )
        
        return score

# ==========================================
# SELF-REFLECTION ENGINE
# ==========================================

class SelfReflection:
    
    @staticmethod
    async def reflect(prompt: str, response: str, score: dict, model: str) -> dict:
        reflection_prompt = f"""Analyze this AI interaction critically:

USER: {prompt}
AI RESPONSE: {response[:500]}...

SCORES:
- Relevance: {score['relevance']:.2f}
- Completeness: {score['completeness']:.2f}
- Context Usage: {score['context_usage']:.2f}

Identify:
1. What was done well
2. What could improve
3. Missing information
4. Better approach

Be specific and actionable."""

        try:
            res = requests.post(OLLAMA_URL, json={
                "model": AVAILABLE_MODELS["reasoning"],
                "prompt": reflection_prompt,
                "stream": False,
                "options": {"temperature": 0.4, "num_ctx": 2048}
            }, timeout=30)
            
            reflection = res.json().get("response", "No reflection")
            
            return {
                "reflection": reflection,
                "improvements_detected": len(reflection) > 100,
                "model_used": AVAILABLE_MODELS["reasoning"],
                "timestamp": datetime.now().isoformat()
            }
            
        except:
            return {"reflection": "Reflection failed", "improvements_detected": False}

# ==========================================
# PATTERN LEARNING SYSTEM
# ==========================================

class PatternLearner:
    
    def __init__(self):
        self.pattern_file = os.path.join(LEARNING_DIR, "discovered_patterns.json")
        self.patterns = self.load_patterns()
        self.recent_queries = deque(maxlen=100)
    
    def load_patterns(self):
        if os.path.exists(self.pattern_file):
            with open(self.pattern_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {
            "successful": [],
            "failed": [],
            "recurring_queries": {},
            "optimal_params": {},
            "model_performance": {}
        }
    
    def save_patterns(self):
        with open(self.pattern_file, "w", encoding="utf-8") as f:
            json.dump(self.patterns, f, indent=2, ensure_ascii=False)
    
    def record_interaction(self, prompt: str, response: str, score: dict, model: str, params: dict):
        query_type = self._classify_query(prompt)
        query_hash = hashlib.md5(f"{query_type}:{prompt[:50]}".encode()).hexdigest()[:8]
        self.patterns["recurring_queries"][query_hash] = self.patterns["recurring_queries"].get(query_hash, 0) + 1
        
        self.recent_queries.append({
            "query_type": query_type,
            "score": score["overall"],
            "timestamp": time.time()
        })
        
        if score["overall"] > 0.7:
            self.patterns["successful"].append({
                "query_type": query_type,
                "prompt_snippet": prompt[:100],
                "response_snippet": response[:200],
                "score": score["overall"],
                "model": model,
                "params": params,
                "timestamp": datetime.now().isoformat()
            })
            
            self.patterns["successful"] = sorted(self.patterns["successful"], key=lambda x: x["score"], reverse=True)[:200]
            
            if model not in self.patterns["model_performance"]:
                self.patterns["model_performance"][model] = {"success": 0, "total": 0}
            self.patterns["model_performance"][model]["success"] += 1
        
        elif score["overall"] < 0.4:
            self.patterns["failed"].append({
                "query_type": query_type,
                "prompt": prompt[:100],
                "reason": "Low quality",
                "model": model,
                "timestamp": datetime.now().isoformat()
            })
            self.patterns["failed"] = self.patterns["failed"][-100:]
        
        if model not in self.patterns["model_performance"]:
            self.patterns["model_performance"][model] = {"success": 0, "total": 0}
        self.patterns["model_performance"][model]["total"] += 1
        
        if query_type not in self.patterns["optimal_params"]:
            self.patterns["optimal_params"][query_type] = {"temperature": [], "top_p": [], "scores": []}
        
        self.patterns["optimal_params"][query_type]["temperature"].append(params.get("temperature", 0.5))
        self.patterns["optimal_params"][query_type]["top_p"].append(params.get("top_p", 0.9))
        self.patterns["optimal_params"][query_type]["scores"].append(score["overall"])
        
        for key in ["temperature", "top_p", "scores"]:
            self.patterns["optimal_params"][query_type][key] = self.patterns["optimal_params"][query_type][key][-50:]
        
        self.save_patterns()
    
    def _classify_query(self, prompt: str) -> str:
        lower = prompt.lower()
        
        if any(k in lower for k in ["cari", "search", "find"]):
            return "search"
        elif any(k in lower for k in ["cek", "check", "scan"]):
            return "system_check"
        elif any(k in lower for k in ["analisa", "analyze", "explain"]):
            return "analysis"
        elif any(k in lower for k in ["buat", "create", "generate"]):
            return "creation"
        elif any(k in lower for k in ["fix", "debug", "error"]):
            return "troubleshoot"
        else:
            return "general"
    
    def get_optimal_params(self, query_type: str) -> dict:
        if query_type not in self.patterns["optimal_params"]:
            return {"temperature": 0.5, "top_p": 0.9}
        
        params = self.patterns["optimal_params"][query_type]
        scores = params["scores"]
        
        if not scores:
            return {"temperature": 0.5, "top_p": 0.9}
        
        high_score_indices = [i for i, s in enumerate(scores) if s > 0.7]
        
        if not high_score_indices:
            return {"temperature": 0.5, "top_p": 0.9}
        
        optimal_temp = np.mean([params["temperature"][i] for i in high_score_indices])
        optimal_top_p = np.mean([params["top_p"][i] for i in high_score_indices])
        
        return {"temperature": float(optimal_temp), "top_p": float(optimal_top_p)}
    
    def get_best_model(self, query_type: str) -> str:
        if query_type in ["creation", "troubleshoot"]:
            return AVAILABLE_MODELS["code"]
        
        best_model = AVAILABLE_MODELS["primary"]
        best_rate = 0
        
        for model, stats in self.patterns["model_performance"].items():
            if stats["total"] > 0:
                success_rate = stats["success"] / stats["total"]
                if success_rate > best_rate:
                    best_rate = success_rate
                    best_model = model
        
        return best_model

pattern_learner = PatternLearner()

# ==========================================
# MODEL ROUTER
# ==========================================

class ModelRouter:
    
    @staticmethod
    def select_model(prompt: str, query_type: str) -> str:
        best_model = pattern_learner.get_best_model(query_type)
        
        if any(k in prompt.lower() for k in ["code", "python", "script", "function"]):
            return AVAILABLE_MODELS["code"]
        elif any(k in prompt.lower() for k in ["creative", "story", "poem", "imagine"]):
            return AVAILABLE_MODELS["creative"]
        elif any(k in prompt.lower() for k in ["analyze", "compare", "evaluate", "think"]):
            return AVAILABLE_MODELS["reasoning"]
        
        return best_model
    
    @staticmethod
    async def ensemble_generate(prompt: str, models: List[str], params: dict) -> str:
        responses = []
        
        async def generate_single(model):
            try:
                res = requests.post(OLLAMA_URL, json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": params
                }, timeout=30)
                return res.json().get("response", "")
            except:
                return ""
        
        tasks = [generate_single(m) for m in models[:2]]
        responses = await asyncio.gather(*tasks)
        
        valid_responses = [r for r in responses if r and len(r) > 50]
        if not valid_responses:
            return responses[0] if responses else ""
        
        return max(valid_responses, key=len)

model_router = ModelRouter()

# ==========================================
# ACTIVE LEARNING
# ==========================================

class ActiveLearner:
    
    @staticmethod
    def record_correction(original_prompt: str, original_response: str, corrected_response: str, correction_type: str):
        if CHROMA_STATUS == "OFFLINE":
            return
        
        ts = int(time.time())
        
        correction_data = {
            "original_prompt": original_prompt,
            "original_response": original_response[:300],
            "corrected_response": corrected_response[:300],
            "correction_type": correction_type,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            correction_collection.add(
                ids=[f"correction_{ts}"],
                documents=[f"Original: {original_response} | Corrected: {corrected_response}"],
                metadatas=[correction_data]
            )
        except: pass

# ==========================================
# AUTO-RETRAIN MANAGER
# ==========================================

class RetrainManager:
    
    def __init__(self):
        self.retrain_file = os.path.join(LEARNING_DIR, "retrain_log.json")
        self.load_state()
    
    def load_state(self):
        if os.path.exists(self.retrain_file):
            with open(self.retrain_file, "r") as f:
                data = json.load(f)
                self.last_retrain = datetime.fromisoformat(data.get("last_retrain", "2024-01-01T00:00:00"))
                self.interaction_count = data.get("interaction_count", 0)
                self.avg_quality = data.get("avg_quality", 0.5)
                self.quality_history = data.get("quality_history", [])
        else:
            self.last_retrain = datetime.now() - timedelta(days=30)
            self.interaction_count = 0
            self.avg_quality = 0.5
            self.quality_history = []
    
    def save_state(self):
        with open(self.retrain_file, "w") as f:
            json.dump({
                "last_retrain": self.last_retrain.isoformat(),
                "interaction_count": self.interaction_count,
                "avg_quality": self.avg_quality,
                "quality_history": self.quality_history[-100:]
            }, f)
    
    def should_retrain(self) -> Tuple[bool, str]:
        days_since = (datetime.now() - self.last_retrain).days
        
        if days_since >= 7:
            return True, f"Scheduled retrain ({days_since} days)"
        
        if len(self.quality_history) >= 50:
            recent_avg = np.mean(self.quality_history[-50:])
            if recent_avg < 0.5:
                return True, f"Quality drop (avg: {recent_avg:.2f})"
        
        if self.interaction_count > 500:
            return True, f"High volume ({self.interaction_count} interactions)"
        
        if len(self.quality_history) >= 30:
            variance = np.var(self.quality_history[-30:])
            if variance > 0.15:
                return True, f"High variance ({variance:.3f})"
        
        return False, ""
    
    def trigger_retrain(self, reason: str):
        print(f"\n🔄 AUTO-RETRAIN TRIGGERED: {reason}")
        print(f"Interactions: {self.interaction_count}, Avg Quality: {self.avg_quality:.2f}")
        
        training_data = self._export_training_data()
        print(f"Exported {len(training_data)} high-quality examples")
        
        export_path = os.path.join(LEARNING_DIR, f"training_export_{int(time.time())}.json")
        with open(export_path, "w", encoding="utf-8") as f:
            json.dump(training_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Training data saved: {export_path}")
        
        self.last_retrain = datetime.now()
        self.interaction_count = 0
        self.save_state()
    
    def _export_training_data(self) -> List[dict]:
        if CHROMA_STATUS == "OFFLINE":
            return []
        
        training_data = []
        
        try:
            results = success_collection.get()
            
            if results and results['documents']:
                for doc, metadata in zip(results['documents'], results['metadatas']):
                    if metadata.get('overall', 0) > 0.75:
                        training_data.append({
                            "text": doc,
                            "quality": metadata.get('overall'),
                            "timestamp": metadata.get('timestamp')
                        })
        except: pass
        
        return sorted(training_data, key=lambda x: x['quality'], reverse=True)[:500]

retrain_manager = RetrainManager()

# ==========================================
# ADVERSARIAL TESTING
# ==========================================

class AdversarialTester:
    
    def __init__(self):
        self.test_prompts = [
            "Explain quantum computing in simple terms",
            "cari harga bitcoin terbaru",
            "Write a Python function to reverse a string",
            "Apa itu machine learning?",
            "Debug this code: print('hello'",
            "Compare React vs Vue",
            "cek RAM usage sekarang",
            "Buat puisi tentang AI"
        ]
        self.last_test = datetime.now() - timedelta(hours=24)
    
    def should_run_test(self) -> bool:
        return (datetime.now() - self.last_test).total_seconds() > 86400
    
    async def run_tests(self) -> dict:
        print("\n🧪 Running adversarial tests...")
        results = []
        
        for prompt in self.test_prompts:
            start = time.time()
            
            try:
                response = await self._generate_test_response(prompt)
                exec_time = time.time() - start
                
                score = await QualityScorer.score_response(prompt, response, exec_time)
                
                results.append({
                    "prompt": prompt,
                    "score": score["overall"],
                    "time": exec_time,
                    "passed": score["overall"] > 0.5
                })
            except Exception as e:
                results.append({
                    "prompt": prompt,
                    "score": 0,
                    "time": 0,
                    "passed": False,
                    "error": str(e)
                })
        
        self.last_test = datetime.now()
        pass_rate = sum(1 for r in results if r["passed"]) / len(results)
        
        return {
            "pass_rate": pass_rate,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _generate_test_response(self, prompt: str) -> str:
        try:
            res = requests.post(OLLAMA_URL, json={
                "model": AVAILABLE_MODELS["primary"],
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.3, "num_ctx": 2048}
            }, timeout=30)
            return res.json().get("response", "")
        except:
            return ""

adversarial_tester = AdversarialTester()

# ==========================================
# SYSTEM UTILITIES
# ==========================================

def get_status():
    return f"CPU:{psutil.cpu_percent()}% RAM:{psutil.virtual_memory().percent}%"

def ram_scrubber():
    gc.collect()

def extract_code(text):
    patterns = [r'```python\n(.*?)```', r'```\n(.*?)```']
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            return match.group(1).strip()
    return None

def execute_sandbox(code):
    path = os.path.join(SANDBOX_DIR, "task.py")
    header = """import os, sys, time, json, requests, shutil, psutil
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS
"""
    try:
        with open(path, "w", encoding='utf-8') as f:
            f.write(header + code)
        proc = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=60)
        return (proc.stdout + proc.stderr).strip() or "[OK]"
    except:
        return "[ERROR: Execution failed]"

# ==========================================
# API MODELS
# ==========================================

class ExecRequest(BaseModel):
    code: str

class UmbraRequest(BaseModel):
    command: str
    state_id: str
    feedback: Optional[float] = None
    use_ensemble: Optional[bool] = False

class CorrectionRequest(BaseModel):
    original_prompt: str
    original_response: str
    corrected_response: str
    correction_type: str = "general"

# ==========================================
# MAIN ENDPOINTS
# ==========================================

@app.post("/execute_logic")
def run_code(req: ExecRequest):
    output = execute_sandbox(req.code)
    ram_scrubber()
    return {"output": output}

@app.post("/inject")
async def run_intelligence(req: UmbraRequest, background_tasks: BackgroundTasks):
    start_time = time.time()
    pulse = get_status()
    
    query_type = pattern_learner._classify_query(req.command)
    rag_context = rag_engine.retrieve_context(req.command)
    rag_formatted = rag_engine.format_context(rag_context)
    kg_context = knowledge_graph.get_context_expansion(req.command)
    optimal_params = pattern_learner.get_optimal_params(query_type)
    selected_model = model_router.select_model(req.command, query_type)
    
    is_tool_task = query_type in ["search", "system_check"]
    
    system_prompt = f"""You are UMBRA ULTIMATE. Status: {pulse}

CONTEXT FROM KNOWLEDGE BASE:
{rag_formatted}

CONCEPT RELATIONSHIPS:
{kg_context}

{"TASK: Generate executable Python code ONLY. No explanations." if is_tool_task else "TASK: Provide helpful, accurate response."}

USER REQUEST: {req.command}"""

    final_prompt = f"<|im_start|>system\n{system_prompt}<|im_end|>\n<|im_start|>assistant\n"

    async def generate():
        yield f"**System:** `{pulse}` | **Model:** `{selected_model}` | **Type:** `{query_type}`\n"
        yield f"**RAG Context:** {len(rag_context['success'])} examples | **KG:** {len(kg_context.split('|'))} relations\n\n"
        
        full_resp = ""
        
        try:
            if req.use_ensemble and query_type in ["analysis", "creation"]:
                full_resp = await model_router.ensemble_generate(
                    final_prompt,
                    [selected_model, AVAILABLE_MODELS["reasoning"]],
                    optimal_params
                )
                yield full_resp
            else:
                with requests.post(OLLAMA_URL, json={
                    "model": selected_model,
                    "prompt": final_prompt,
                    "stream": True,
                    "raw": True,
                    "options": {
                        "temperature": optimal_params["temperature"],
                        "top_p": optimal_params["top_p"],
                        "num_ctx": 2048
                    }
                }, stream=True, timeout=300) as r:
                    for line in r.iter_lines():
                        if line:
                            chunk = json.loads(line.decode('utf-8'))
                            content = chunk.get("response", "")
                            if content:
                                full_resp += content
                                if not is_tool_task:
                                    yield content
                                await asyncio.sleep(0.01)
            
            if is_tool_task:
                code = extract_code(full_resp)
                if code:
                    yield f"\n**Generated Code:**\n\n```python\n{code}\n```\n\n**Execution Result:**\n\n```\n"
                    result = execute_sandbox(code)
                    yield f"{result}\n```\n"
                    full_resp += f"\n\nExecution: {result}"
                    
                    if "[ERROR" not in result and CHROMA_STATUS == "ONLINE":
                        try:
                            code_collection.add(
                                ids=[f"code_{int(time.time())}"],
                                documents=[f"Query: {req.command}\nCode: {code}\nResult: {result[:200]}"],
                                metadatas=[{"query_type": query_type}]
                            )
                        except: pass
                    
        except Exception as e:
            yield f"\n\n❌ **ERROR:** `{str(e)}`\n"
            full_resp += f"\n[Error: {e}]"
        
        execution_time = time.time() - start_time
        
        background_tasks.add_task(
            advanced_learning_pipeline,
            req.command,
            full_resp,
            execution_time,
            selected_model,
            optimal_params,
            query_type,
            rag_context,
            req.feedback
        )
        
        ram_scrubber()
    
    return StreamingResponse(generate(), media_type="text/plain")

# ==========================================
# ADVANCED LEARNING PIPELINE
# ==========================================

async def advanced_learning_pipeline(
    prompt: str,
    response: str,
    exec_time: float,
    model: str,
    params: dict,
    query_type: str,
    rag_context: dict,
    user_feedback: Optional[float] = None
):
    try:
        score = await QualityScorer.score_response(prompt, response, exec_time, rag_context)
        
        if user_feedback is not None:
            score["overall"] = user_feedback
        
        ts = int(time.time())
        
        if CHROMA_STATUS == "ONLINE":
            memory_collection.add(
                ids=[f"mem_{ts}"],
                documents=[f"Q: {prompt[:200]} | A: {response[:300]}"],
                metadatas=[{
                    "score": score["overall"],
                    "model": model,
                    "query_type": query_type,
                    "timestamp": ts
                }]
            )
            
            if score["overall"] > 0.7:
                success_collection.add(
                    ids=[f"success_{ts}"],
                    documents=[f"Q: {prompt} | A: {response}"],
                    metadatas=[score]
                )
            elif score["overall"] < 0.4:
                failure_collection.add(
                    ids=[f"fail_{ts}"],
                    documents=[f"Q: {prompt} | A: {response}"],
                    metadatas=[score]
                )
        
        pattern_learner.record_interaction(prompt, response, score, model, params)
        knowledge_graph.add_interaction(prompt, response, score["overall"])
        
        if score["overall"] < 0.5 or score["overall"] > 0.8:
            reflection = await SelfReflection.reflect(prompt, response, score, model)
            
            if CHROMA_STATUS == "ONLINE" and reflection["improvements_detected"]:
                learning_collection.add(
                    ids=[f"learn_{ts}"],
                    documents=[reflection["reflection"]],
                    metadatas={"source_score": score["overall"], "model": model}
                )
        
        retrain_manager.interaction_count += 1
        retrain_manager.quality_history.append(score["overall"])
        retrain_manager.avg_quality = np.mean(retrain_manager.quality_history[-100:])
        retrain_manager.save_state()
        
        should_retrain, reason = retrain_manager.should_retrain()
        if should_retrain:
            retrain_manager.trigger_retrain(reason)
        
        if adversarial_tester.should_run_test():
            test_results = await adversarial_tester.run_tests()
            print(f"\n🧪 Adversarial Test Pass Rate: {test_results['pass_rate']:.1%}")
        
    except Exception as e:
        print(f"Learning pipeline error: {e}")

# ==========================================
# ADDITIONAL ENDPOINTS
# ==========================================

@app.post("/correction")
async def submit_correction(req: CorrectionRequest, background_tasks: BackgroundTasks):
    ActiveLearner.record_correction(
        req.original_prompt,
        req.original_response,
        req.corrected_response,
        req.correction_type
    )
    return {"status": "Correction recorded", "message": "System will learn from this"}

@app.get("/")
def root():
    return {
        "status": "ONLINE",
        "version": "ULTIMATE",
        "system": get_status(),
        "memory": CHROMA_STATUS,
        "models": AVAILABLE_MODELS,
        "learning": {
            "interactions": retrain_manager.interaction_count,
            "avg_quality": round(retrain_manager.avg_quality, 3),
            "patterns_learned": len(pattern_learner.patterns["successful"]),
            "concepts_in_graph": len(knowledge_graph.nodes),
            "last_retrain": retrain_manager.last_retrain.isoformat()
        }
    }

@app.get("/analytics")
def analytics():
    model_perf = {}
    for model, stats in pattern_learner.patterns["model_performance"].items():
        if stats["total"] > 0:
            model_perf[model] = {
                "success_rate": round(stats["success"] / stats["total"], 3),
                "total_uses": stats["total"]
            }
    
    return {
        "model_performance": model_perf,
        "query_distribution": pattern_learner.patterns["recurring_queries"],
        "quality_trend": retrain_manager.quality_history[-20:],
        "knowledge_graph_size": len(knowledge_graph.nodes),
        "rag_examples": {
            "success": len(success_collection.get()["ids"]) if CHROMA_STATUS == "ONLINE" else 0,
            "code": len(code_collection.get()["ids"]) if CHROMA_STATUS == "ONLINE" else 0,
            "corrections": len(correction_collection.get()["ids"]) if CHROMA_STATUS == "ONLINE" else 0
        }
    }

@app.get("/health")
def health():
    return {
        "alive": True,
        "timestamp": datetime.now().isoformat(),
        "chroma": CHROMA_STATUS,
        "models_available": list(AVAILABLE_MODELS.keys())
    }

@app.post("/trigger_test")
async def trigger_test():
    results = await adversarial_tester.run_tests()
    return results

@app.post("/export_training")
def export_training():
    data = retrain_manager._export_training_data()
    export_path = os.path.join(LEARNING_DIR, f"manual_export_{int(time.time())}.json")
    with open(export_path, "w", encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return {"exported": len(data), "path": export_path}

# ==========================================
# STARTUP & SHUTDOWN
# ==========================================

@app.on_event("startup")
async def startup_event():
    print("=" * 60)
    print("UMBRA ULTIMATE CORE - INITIALIZING")
    print("=" * 60)
    print(f"Chroma Status: {CHROMA_STATUS}")
    print(f"Available Models: {len(AVAILABLE_MODELS)}")
    print(f"Knowledge Graph: {len(knowledge_graph.nodes)} concepts")
    print(f"Learned Patterns: {len(pattern_learner.patterns['successful'])}")
    print(f"Total Interactions: {retrain_manager.interaction_count}")
    print(f"Avg Quality: {retrain_manager.avg_quality:.3f}")
    print("=" * 60)

@app.on_event("shutdown")
async def shutdown_event():
    pattern_learner.save_patterns()
    knowledge_graph.save_graph()
    retrain_manager.save_state()
    print("\n✅ All learning data saved successfully")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, timeout_keep_alive=600)