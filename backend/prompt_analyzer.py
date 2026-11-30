import re
from typing import Dict, List, Any
from collections import Counter

class PromptAnalyzer:
    """Analyze prompts to determine optimal model selection with cost focus"""
    
    # Keywords for different task types
    TASK_KEYWORDS = {
        "coding": ["code", "function", "class", "debug", "error", "bug", "implement", "program", "script"],
        "explanation": ["explain", "what is", "how does", "why", "describe", "clarify"],
        "creative": ["write", "create", "generate", "story", "poem", "creative"],
        "analysis": ["analyze", "evaluate", "compare", "review", "assess"],
        "translation": ["translate", "convert"],
        "simple_qa": ["what", "when", "who", "how", "where", "which"]
    }
    
    # Technical domains
    TECHNICAL_DOMAINS = {
        "python": ["python", "django", "flask", "pandas", "numpy"],
        "javascript": ["javascript", "react", "node", "npm", "typescript"],
        "web": ["html", "css", "frontend", "backend", "api"],
        "data": ["sql", "database", "data", "query", "pandas"],
        "ai_ml": ["machine learning", "neural", "model", "ai", "deep learning"]
    }
    
    def analyze(self, prompt: str, conversation_history: List[Dict] = None, cost_sensitivity: int = 50) -> Dict[str, Any]:
        """Comprehensive prompt analysis for cost-optimized routing
        
        Args:
            prompt: User's query text
            conversation_history: Previous messages for context
            cost_sensitivity: Cost preference level (0-100)
                0-33: Ultra Budget - always use cheapest models
                34-66: Balanced - intelligent cost optimization (default)
                67-100: Performance - prioritize quality for complex tasks
        """
        
        # Basic metrics
        length = len(prompt)
        word_count = len(prompt.split())
        
        # Detect task type
        task_type = self._detect_task_type(prompt)
        
        # Detect technical domain
        domain = self._detect_domain(prompt)
        
        # Code presence
        has_code = self._has_code_block(prompt)
        
        # Complexity score (0-10)
        complexity = self._estimate_complexity(prompt, has_code)
        
        # Contextual analysis
        context_info = self._analyze_context(conversation_history) if conversation_history else {}
        
        # Cost-benefit recommendation (with user's cost preference)
        recommendation = self._get_cost_optimized_recommendation(
            length, complexity, task_type, domain, has_code, context_info, cost_sensitivity
        )
        
        return {
            "length": length,
            "word_count": word_count,
            "task_type": task_type,
            "domain": domain,
            "has_code": has_code,
            "complexity": complexity,
            "context": context_info,
            "cost_sensitivity": cost_sensitivity,
            "recommendation": recommendation
        }
    
    def _detect_task_type(self, prompt: str) -> str:
        """Detect the type of task from the prompt"""
        prompt_lower = prompt.lower()
        
        scores = {}
        for task, keywords in self.TASK_KEYWORDS.items():
            scores[task] = sum(1 for kw in keywords if kw in prompt_lower)
        
        if max(scores.values()) == 0:
            return "general"
        
        return max(scores, key=scores.get)
    
    def _detect_domain(self, prompt: str) -> str:
        """Detect technical domain"""
        prompt_lower = prompt.lower()
        
        for domain, keywords in self.TECHNICAL_DOMAINS.items():
            if any(kw in prompt_lower for kw in keywords):
                return domain
        
        return "general"
    
    def _has_code_block(self, prompt: str) -> bool:
        """Check if prompt contains code"""
        # Check for code markers
        code_indicators = ["```", "def ", "function ", "class ", "import ", "const ", "let ", "var "]
        return any(indicator in prompt for indicator in code_indicators)
    
    def _estimate_complexity(self, prompt: str, has_code: bool) -> int:
        """Estimate complexity on scale 1-10"""
        score = 1
        
        # Length factor
        if len(prompt) > 500:
            score += 2
        elif len(prompt) > 200:
            score += 1
        
        # Code presence
        if has_code:
            score += 2
        
        # Question marks (multiple questions = complex)
        question_count = prompt.count("?")
        score += min(question_count, 2)
        
        # Technical terms
        if re.search(r'\b(algorithm|architecture|optimization|performance)\b', prompt.lower()):
            score += 2
        
        return min(score, 10)
    
    def _analyze_context(self, history: List[Dict]) -> Dict[str, Any]:
        """Analyze conversation context"""
        if not history or len(history) < 2:
            return {"depth": 0, "topic": "new"}
        
        # Count messages
        depth = len(history)
        
        # Analyze recent topics
        recent_content = " ".join([
            str(msg.get("content", "")) for msg in history[-5:]
        ]).lower()
        
        # Detect if coding conversation
        is_coding = any(kw in recent_content for kw in ["code", "function", "bug", "error"])
        
        return {
            "depth": depth,
            "is_coding_conversation": is_coding,
            "message_count": depth
        }
    
    def _get_cost_optimized_recommendation(
        self, length: int, complexity: int, task_type: str, 
        domain: str, has_code: bool, context: Dict, cost_sensitivity: int = 50
    ) -> Dict[str, Any]:
        """
        Recommend model based on INTELLIGENT COST OPTIMIZATION + USER PREFERENCE
        
        Cost Sensitivity Modes:
        - Ultra Budget (0-33): Always cheapest models, ignore complexity
        - Balanced (34-66): Smart cost-complexity balancing (default behavior)
        - Performance (67-100): Premium models for complex tasks
        
        Key Principle: Complexity + Task Type matters, NOT just length!
        - Long + Simple → ULTRA_CHEAP 
        - Long + Complex → PREMIUM 
        - Short + Complex → PREMIUM 
        - Short + Simple → ULTRA_CHEAP 
        """
        
        # Cost tiers — Tier 1 / 2 / 3 (direct provider IDs only)
        ULTRA_CHEAP = [
            "gemini/gemini-3.5-flash-lite",
            "gemini/gemini-3.5-flash",
            "anthropic/claude-haiku-4-5-20251001",
            "deepseek/deepseek-chat"
        ]
        BUDGET = [
            "gemini/gemini-3.5-flash",
            "gemini/gemini-3.5-flash-lite",
            "anthropic/claude-haiku-4-5-20251001",
            "openai/gpt-4o-mini"
        ]
        BALANCED = [
            "gemini/gemini-3.6-flash",
            "anthropic/claude-sonnet-4-5-20250929",
            "anthropic/claude-sonnet-4-6",
            "deepseek/deepseek-reasoner"
        ]
        PREMIUM = [
            "anthropic/claude-sonnet-5",
            "anthropic/claude-sonnet-4-6",
            "anthropic/claude-opus-5",
            "gemini/gemini-3.6-flash",
            "openai/gpt-4o"
        ]
        
        # Default to BUDGET (safe middle ground)
        recommended_tier = BUDGET
        tier_name = "budget"
        reasoning = []
        
        # =====================================================
        # MODE 1: ULTRA BUDGET (0-33) - Force Cheapest
        # =====================================================
        if cost_sensitivity <= 33:
            reasoning.append(f"💵 Ultra Budget mode (sensitivity: {cost_sensitivity}%) - using cheapest models regardless of complexity")
            recommended_tier = ULTRA_CHEAP
            tier_name = "ultra_cheap"
            
            return {
                "tier": tier_name,
                "models": recommended_tier,
                "primary_model": recommended_tier[0],
                "reasoning": " | ".join(reasoning)
            }
        
        # =====================================================
        # MODE 3: PERFORMANCE (67-100) - Quality First
        # =====================================================
        if cost_sensitivity >= 67:
            # Use premium for any moderate-to-high complexity
            if complexity >= 5:
                reasoning.append(f"🚀 Performance mode (sensitivity: {cost_sensitivity}%) + complexity {complexity}/10 - using premium models")
                recommended_tier = PREMIUM
                tier_name = "premium"
                
                return {
                    "tier": tier_name,
                    "models": recommended_tier,
                    "primary_model": recommended_tier[0],
                    "reasoning": " | ".join(reasoning)
                }
            
            # Even simple tasks get at least BALANCED tier in performance mode
            elif complexity >= 3:
                reasoning.append(f"🚀 Performance mode - using balanced tier for quality")
                recommended_tier = BALANCED
                tier_name = "balanced"
                
                return {
                    "tier": tier_name,
                    "models": recommended_tier,
                    "primary_model": recommended_tier[0],
                    "reasoning": " | ".join(reasoning)
                }
        
        # =====================================================
        # MODE 2: BALANCED (34-66) - Intelligent Optimization
        # =====================================================
        reasoning.append(f"⚖️ Balanced mode (sensitivity: {cost_sensitivity}%)")
        
        # 1. ULTRA_CHEAP Cases (Low complexity OR simple tasks)
        if complexity <= 3 or task_type == "simple_qa":
            reasoning.append(f"Low complexity ({complexity}/10) or simple Q&A - ultra cheap models sufficient")
            recommended_tier = ULTRA_CHEAP
            tier_name = "ultra_cheap"
            
        # 2. ULTRA_CHEAP for long but SIMPLE content
        elif length > 1000 and complexity <= 5 and task_type in ["translation", "explanation"]:
            reasoning.append(f"Long ({length} chars) but simple task ({task_type}) - ultra cheap OK")
            recommended_tier = ULTRA_CHEAP
            tier_name = "ultra_cheap"
        
        # 3. PREMIUM for high complexity (regardless of length!)
        elif complexity >= 8:
            reasoning.append(f"Very high complexity ({complexity}/10) - premium model needed")
            recommended_tier = PREMIUM
            tier_name = "premium"
        
        # 4. PREMIUM for complex + long
        elif complexity >= 6 and length > 800:
            reasoning.append(f"High complexity ({complexity}/10) + long prompt - premium recommended")
            recommended_tier = PREMIUM
            tier_name = "premium"
        
        # 5. BALANCED for coding tasks with moderate complexity
        elif task_type == "coding" and complexity >= 5:
            reasoning.append(f"Coding task with moderate complexity - balanced tier")
            recommended_tier = BALANCED
            tier_name = "balanced"
        
        # 6. BUDGET for specialized domains
        elif domain in ["python", "javascript", "web", "data"]:
            reasoning.append(f"Specialized domain ({domain}) - budget tier for reliability")
            recommended_tier = BUDGET
            tier_name = "budget"
        
        # 7. BALANCED for extended conversations with context
        elif context.get("is_coding_conversation") and context.get("depth", 0) > 5:
            reasoning.append("Extended coding conversation - balanced tier for consistency")
            recommended_tier = BALANCED
            tier_name = "balanced"
        
        # 8. BUDGET for analysis tasks
        elif task_type == "analysis":
            reasoning.append("Analysis task - budget tier for thoroughness")
            recommended_tier = BUDGET
            tier_name = "budget"
        
        # 9. Default: BUDGET (if nothing else matched)
        else:
            reasoning.append("General task - budget tier as safe default")
            recommended_tier = BUDGET
            tier_name = "budget"
        
        return {
            "tier": tier_name,
            "models": recommended_tier,
            "primary_model": recommended_tier[0],
            "reasoning": " | ".join(reasoning)
        }


# Global analyzer instance
prompt_analyzer = PromptAnalyzer()
