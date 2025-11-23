"""
ClimateGenie Agents Module
Multi-agent system powered by IBM Granite and Genie.ai framework
"""

from typing import List, Dict, Any, Optional
from loguru import logger
from abc import ABC, abstractmethod

try:
    from ibm_watsonx_ai.foundation_models import Model
    from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
    WATSONX_AVAILABLE = True
except ImportError:
    logger.warning("IBM Watsonx AI not installed")
    WATSONX_AVAILABLE = False

from config.settings import get_settings, SYSTEM_PROMPTS
from src.database.vector_store import RetrievalAugmentedGeneration


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.settings = get_settings()
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize Granite model"""
        if not WATSONX_AVAILABLE:
            raise RuntimeError("IBM Watsonx AI not available")
        
        try:
            credentials = {
                "url": self.settings.watsonx_url,
                "apikey": self.settings.watsonx_api_key
            }
            
            # Model parameters
            params = {
                GenParams.DECODING_METHOD: "greedy",
                GenParams.MAX_NEW_TOKENS: 2000,
                GenParams.MIN_NEW_TOKENS: 1,
                GenParams.TEMPERATURE: 0.7,
                GenParams.TOP_K: 50,
                GenParams.TOP_P: 0.95,
                GenParams.REPETITION_PENALTY: 1.1
            }
            
            self.model = Model(
                model_id=self.settings.granite_model_id,
                credentials=credentials,
                project_id=self.settings.watsonx_project_id,
                params=params
            )
            
            logger.info(f"{self.agent_name} model initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize {self.agent_name} model: {str(e)}")
            raise
    
    def generate_response(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> str:
        """
        Generate response from Granite model
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated text response
        """
        try:
            # Update params if specified
            if max_tokens or temperature:
                params = self.model.params.copy()
                if max_tokens:
                    params[GenParams.MAX_NEW_TOKENS] = max_tokens
                if temperature:
                    params[GenParams.TEMPERATURE] = temperature
                
                # Create temporary model with new params
                model = Model(
                    model_id=self.settings.granite_model_id,
                    credentials={
                        "url": self.settings.watsonx_url,
                        "apikey": self.settings.watsonx_api_key
                    },
                    project_id=self.settings.watsonx_project_id,
                    params=params
                )
                response = model.generate_text(prompt)
            else:
                response = self.model.generate_text(prompt)
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"Error generating response in {self.agent_name}: {str(e)}")
            raise
    
    @abstractmethod
    def process(self, **kwargs) -> Dict[str, Any]:
        """Process agent-specific task - must be implemented by subclasses"""
        pass


class QAAgent(BaseAgent):
    """Q&A Agent for answering climate-related questions"""
    
    def __init__(self):
        super().__init__("QA Agent")
        self.rag = RetrievalAugmentedGeneration()
        self.system_prompt = SYSTEM_PROMPTS["qa_agent"]
    
    def process(
        self,
        question: str,
        language: str = "en",
        n_contexts: int = 5
    ) -> Dict[str, Any]:
        """
        Answer a question using RAG
        
        Args:
            question: User's question
            language: Response language
            n_contexts: Number of context chunks to retrieve
            
        Returns:
            Dict with answer, sources, and confidence
        """
        logger.info(f"QA Agent processing question: {question[:100]}...")
        
        # Retrieve relevant context
        context_texts, sources = self.rag.retrieve_context(
            query=question,
            n_results=n_contexts
        )
        
        # Build context string
        context = self.rag.build_context_string(context_texts)
        
        # Build prompt
        prompt = f"""{self.system_prompt}

Context from climate documents:
{context}

User Question: {question}

Instructions:
- Answer based on the provided context
- Cite specific sources when making claims
- If the context doesn't contain the answer, say so clearly
- Provide confidence level: HIGH (directly from sources), MEDIUM (inferred), or LOW (uncertain)
- If language is not English, respond in: {language}

Answer:"""
        
        # Generate response
        answer = self.generate_response(prompt, max_tokens=1500)
        
        # Parse confidence (simple heuristic)
        confidence = "MEDIUM"
        if "HIGH confidence" in answer or "directly" in answer.lower():
            confidence = "HIGH"
        elif "uncertain" in answer.lower() or "LOW confidence" in answer:
            confidence = "LOW"
        
        result = {
            "question": question,
            "answer": answer,
            "sources": sources,
            "confidence": confidence,
            "language": language,
            "context_count": len(context_texts)
        }
        
        logger.info(f"QA Agent completed. Confidence: {confidence}")
        return result


class AdaptationPlanningAgent(BaseAgent):
    """Agent for generating climate adaptation plans"""
    
    def __init__(self):
        super().__init__("Adaptation Planning Agent")
        self.rag = RetrievalAugmentedGeneration()
        self.system_prompt = SYSTEM_PROMPTS["planning_agent"]
    
    def process(
        self,
        location: str,
        vulnerabilities: List[str],
        sector: str,
        resources: str = "limited",
        time_horizon: str = "5 years",
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Generate comprehensive adaptation plan
        
        Args:
            location: Geographic location
            vulnerabilities: List of climate vulnerabilities
            sector: Primary sector (agriculture, water, etc.)
            resources: Resource level (limited, moderate, substantial)
            time_horizon: Planning timeframe
            language: Output language
            
        Returns:
            Dict with adaptation plan components
        """
        logger.info(f"Planning Agent generating plan for {location}, sector: {sector}")
        
        # Retrieve relevant adaptation strategies
        search_query = f"{sector} adaptation strategies for {', '.join(vulnerabilities)} in {location}"
        context_texts, sources = self.rag.retrieve_context(
            query=search_query,
            n_results=8
        )
        
        context = self.rag.build_context_string(context_texts)
        
        # Build comprehensive planning prompt
        prompt = f"""{self.system_prompt}

Context from adaptation literature:
{context}

Planning Parameters:
- Location: {location}
- Primary Vulnerabilities: {', '.join(vulnerabilities)}
- Sector: {sector}
- Available Resources: {resources}
- Time Horizon: {time_horizon}

Generate a comprehensive climate adaptation plan with the following structure:

1. SITUATION ASSESSMENT
- Brief overview of climate risks for this location and sector
- Priority vulnerabilities based on impact and urgency

2. ADAPTATION STRATEGIES (ranked by priority)
For each strategy, include:
- Description and rationale
- Implementation requirements
- Estimated costs and timeline
- Expected benefits
- Potential barriers

3. IMPLEMENTATION ROADMAP
- Immediate actions (0-12 months)
- Medium-term actions (1-3 years)
- Long-term actions (3-5 years)

4. RESOURCE REQUIREMENTS
- Financial resources needed
- Technical capacity requirements
- Institutional support needed

5. MONITORING & EVALUATION
- Key indicators to track
- Evaluation timeline
- Success criteria

If language is not English, respond in: {language}

Adaptation Plan:"""
        
        # Generate plan
        plan = self.generate_response(prompt, max_tokens=3000, temperature=0.8)
        
        result = {
            "location": location,
            "sector": sector,
            "vulnerabilities": vulnerabilities,
            "plan": plan,
            "sources": sources,
            "time_horizon": time_horizon,
            "language": language
        }
        
        logger.info(f"Planning Agent completed plan for {location}")
        return result


class FundingMatchingAgent(BaseAgent):
    """Agent for matching projects to funding opportunities"""
    
    def __init__(self):
        super().__init__("Funding Matching Agent")
        self.rag = RetrievalAugmentedGeneration()
        self.system_prompt = SYSTEM_PROMPTS["funding_agent"]
    
    def process(
        self,
        project_description: str,
        location: str,
        sector: str,
        budget_range: str = "unknown",
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Find matching funding opportunities
        
        Args:
            project_description: Description of the adaptation project
            location: Project location
            sector: Primary sector
            budget_range: Estimated budget needs
            language: Output language
            
        Returns:
            Dict with funding matches and guidance
        """
        logger.info(f"Funding Agent searching for {sector} project in {location}")
        
        # Retrieve funding information
        search_query = f"climate adaptation funding {sector} {location}"
        context_texts, sources = self.rag.retrieve_context(
            query=search_query,
            n_results=10,
            filter_by_type="funding_doc"
        )
        
        context = self.rag.build_context_string(context_texts)
        
        # Build funding matching prompt
        prompt = f"""{self.system_prompt}

Funding Database Context:
{context}

Project Information:
- Description: {project_description}
- Location: {location}
- Sector: {sector}
- Budget Range: {budget_range}

Analyze the funding database and provide:

1. TOP FUNDING MATCHES (ranked by fit)
For each match, include:
- Funding Source Name
- Fit Score (HIGH/MEDIUM/LOW) with reasoning
- Eligibility criteria
- Funding amount range
- Application deadline (if known)
- Key requirements

2. APPLICATION GUIDANCE
- Suggested approach for strongest applications
- Common success factors
- Typical timeline from application to funding
- Similar successful projects

3. ALTERNATIVE FUNDING PATHS
- Other potential funding combinations
- Co-financing opportunities
- Phased funding approach

If language is not English, respond in: {language}

Funding Analysis:"""
        
        # Generate funding matches
        analysis = self.generate_response(prompt, max_tokens=2500, temperature=0.7)
        
        result = {
            "project_description": project_description,
            "location": location,
            "sector": sector,
            "funding_analysis": analysis,
            "sources": sources,
            "language": language
        }
        
        logger.info(f"Funding Agent completed analysis")
        return result


class TranslationAgent(BaseAgent):
    """Agent for translating climate content to local languages"""
    
    def __init__(self):
        super().__init__("Translation Agent")
        self.system_prompt = SYSTEM_PROMPTS["translation_agent"]
    
    def process(
        self,
        text: str,
        source_language: str,
        target_language: str,
        technical_level: str = "general"
    ) -> Dict[str, Any]:
        """
        Translate text while preserving technical accuracy
        
        Args:
            text: Text to translate
            source_language: Source language code
            target_language: Target language code
            technical_level: Level of technical detail (general, intermediate, expert)
            
        Returns:
            Dict with translated text and notes
        """
        logger.info(f"Translation Agent: {source_language} → {target_language}")
        
        # Build translation prompt
        prompt = f"""{self.system_prompt}

Source Language: {source_language}
Target Language: {target_language}
Technical Level: {technical_level}

Text to Translate:
{text}

Instructions:
- Translate concepts accurately, not just words
- Preserve technical accuracy
- Adapt to cultural context where appropriate
- Maintain any citations or sources
- Note any terms that are difficult to translate

Translation:"""
        
        # Generate translation
        translated = self.generate_response(prompt, max_tokens=2000, temperature=0.5)
        
        result = {
            "source_text": text,
            "translated_text": translated,
            "source_language": source_language,
            "target_language": target_language,
            "technical_level": technical_level
        }
        
        logger.info("Translation completed")
        return result


class AgentOrchestrator:
    """Orchestrate multi-agent workflows"""
    
    def __init__(self):
        self.qa_agent = QAAgent()
        self.planning_agent = AdaptationPlanningAgent()
        self.funding_agent = FundingMatchingAgent()
        self.translation_agent = TranslationAgent()
    
    def process_query(
        self,
        query: str,
        query_type: str = "qa",
        language: str = "en",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Route query to appropriate agent(s)
        
        Args:
            query: User query
            query_type: Type of query (qa, planning, funding, translate)
            language: Response language
            **kwargs: Additional parameters for specific agents
            
        Returns:
            Agent response
        """
        logger.info(f"Orchestrator routing {query_type} query")
        
        if query_type == "qa":
            return self.qa_agent.process(
                question=query,
                language=language,
                **kwargs
            )
        
        elif query_type == "planning":
            return self.planning_agent.process(
                language=language,
                **kwargs
            )
        
        elif query_type == "funding":
            return self.funding_agent.process(
                language=language,
                **kwargs
            )
        
        elif query_type == "translate":
            return self.translation_agent.process(**kwargs)
        
        else:
            raise ValueError(f"Unknown query type: {query_type}")
    
    def multilingual_qa(
        self,
        question: str,
        target_languages: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        """
        Answer question in multiple languages
        
        Args:
            question: Question to answer
            target_languages: List of language codes
            
        Returns:
            Dict mapping language to response
        """
        responses = {}
        
        # Get answer in English first
        en_response = self.qa_agent.process(question, language="en")
        responses["en"] = en_response
        
        # Translate to other languages
        for lang in target_languages:
            if lang != "en":
                translated = self.translation_agent.process(
                    text=en_response["answer"],
                    source_language="en",
                    target_language=lang
                )
                responses[lang] = {
                    **en_response,
                    "answer": translated["translated_text"],
                    "language": lang
                }
        
        return responses


def test_agents():
    """Test agent functionality"""
    logger.info("Testing ClimateGenie agents...")
    
    # Test QA Agent
    logger.info("\n=== Testing QA Agent ===")
    qa_agent = QAAgent()
    qa_result = qa_agent.process(
        question="What are effective drought adaptation strategies for smallholder farmers?"
    )
    logger.info(f"Answer: {qa_result['answer'][:200]}...")
    logger.info(f"Confidence: {qa_result['confidence']}")
    logger.info(f"Sources: {len(qa_result['sources'])}")
    
    # Test Planning Agent
    logger.info("\n=== Testing Planning Agent ===")
    planning_agent = AdaptationPlanningAgent()
    plan_result = planning_agent.process(
        location="Bangladesh",
        vulnerabilities=["Flooding", "Sea Level Rise"],
        sector="Agriculture",
        resources="limited"
    )
    logger.info(f"Plan preview: {plan_result['plan'][:200]}...")
    
    # Test Orchestrator
    logger.info("\n=== Testing Orchestrator ===")
    orchestrator = AgentOrchestrator()
    result = orchestrator.process_query(
        query="What crops are drought-resistant?",
        query_type="qa",
        language="en"
    )
    logger.info(f"Orchestrated response: {result['answer'][:200]}...")


if __name__ == "__main__":
    test_agents()
