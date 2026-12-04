"""Navigation catalogue, question bank, and dashboard content."""
from __future__ import annotations

NAVIGATION = {
    "🏠 Dashboard": {
        "group": "Workspace",
        "description": "A quick overview of your academic workspace and recent activity.",
        "icon": "🏠",
        "questions": [
            "What information is available in the university knowledge base?",
            "Give me an overview of the university documents you can answer from.",
            "Which academic topics are covered in the available documents?",
            "How should I ask questions to get accurate answers?",
            "Summarise the purpose of this academic assistant.",
        ],
    },
    "💬 Academic Assistant": {
        "group": "Workspace",
        "description": "Ask natural-language questions and receive document-grounded responses.",
        "icon": "💬",
        "questions": [
            "Explain a topic from my university documents in simple language.",
            "Give me a short answer followed by a detailed explanation.",
            "Summarise the most important points in the relevant documents.",
            "Explain this concept step by step with an example.",
            "Compare two concepts mentioned in the documents.",
            "Create a structured answer using headings and bullet points.",
            "What evidence in the documents supports this answer?",
            "What information is missing from the available documents?",
        ],
    },
    "📚 Syllabus & Curriculum": {
        "group": "Academics",
        "description": "Explore course structures, subjects, units, and syllabus topics.",
        "icon": "📚",
        "questions": [
            "Show the syllabus for my course.",
            "List the units and topics in the syllabus document.",
            "Explain Unit 1 of my syllabus in detail.",
            "What are the important topics in each unit?",
            "Which subjects are mentioned in the available syllabus documents?",
            "Make a unit-wise study plan from the syllabus.",
            "Create concise notes for every topic in Unit 2.",
            "Explain the learning objectives stated in the syllabus.",
            "Identify topics that appear in more than one unit.",
            "Prepare a checklist to complete this syllabus.",
        ],
    },
    "📝 Exam Preparation": {
        "group": "Academics",
        "description": "Prepare revision notes, practice material, and exam-style answers.",
        "icon": "📝",
        "questions": [
            "Prepare important exam questions from my syllabus.",
            "Explain this topic as a 2-mark examination answer.",
            "Write a structured 5-mark answer from the university documents.",
            "Write a detailed 10-mark answer using the available material.",
            "Create short revision notes for this unit.",
            "Explain the important definitions from my syllabus.",
            "Create a one-day revision plan for this subject.",
            "Generate a mock test from the indexed syllabus.",
            "List the key points I should include in an exam answer.",
            "Create last-minute revision notes for this chapter.",
        ],
    },
    "📄 Previous Year Papers": {
        "group": "Academics",
        "description": "Search question-paper content when previous-year papers are indexed.",
        "icon": "📄",
        "questions": [
            "What previous-year question papers are available?",
            "Find questions related to a topic in the question papers.",
            "Identify repeated questions in the available papers.",
            "Organise available questions unit-wise.",
            "Show long-answer questions found in the papers.",
            "Show short-answer questions found in the papers.",
            "Which topics appear most frequently in the available papers?",
            "Create a practice paper based on the indexed question papers.",
        ],
    },
    "📢 Notices & Announcements": {
        "group": "University",
        "description": "Find information in indexed notices and announcements.",
        "icon": "📢",
        "questions": [
            "What university notices are available in the documents?",
            "Summarise the important points in the available notices.",
            "Are there examination-related notices in the indexed documents?",
            "Find notices mentioning deadlines or important dates.",
            "What instructions are mentioned in the available notices?",
            "Which notices mention student activities or events?",
            "Summarise the eligibility conditions in the relevant notice.",
        ],
    },
    "⚖️ Rules & Regulations": {
        "group": "University",
        "description": "Ask about academic rules, policies, and regulations in indexed files.",
        "icon": "⚖️",
        "questions": [
            "What academic regulations are available in the documents?",
            "Explain the examination rules mentioned in the regulations.",
            "What attendance requirements are stated in the documents?",
            "Explain the grading or evaluation rules.",
            "Summarise the important rules for students.",
            "What is the procedure described for revaluation?",
            "Find rules related to internal assessment.",
            "What conditions are mentioned for examination eligibility?",
        ],
    },
    "📖 Study Support": {
        "group": "Learning Tools",
        "description": "Convert document information into study-friendly learning material.",
        "icon": "📖",
        "questions": [
            "Explain this topic in simple language with an example.",
            "Create flashcards from the selected topic.",
            "Make 10 practice questions with answers from my syllabus.",
            "Compare important concepts from this unit in a table.",
            "Give me key terms and definitions for revision.",
            "Explain the topic step by step for a beginner.",
            "Create a glossary of important terms from this chapter.",
            "Give me a quick self-assessment quiz from the documents.",
            "Create a concept map outline for this topic.",
        ],
    },
    "🗂️ My Saved Prompts": {
        "group": "Learning Tools",
        "description": "Reuse questions that you have saved during this browser session.",
        "icon": "🗂️",
        "questions": [],
    },
    "ℹ️ About the Project": {
        "group": "Information",
        "description": "Understand the architecture and technology behind this RAG application.",
        "icon": "ℹ️",
        "questions": [
            "What is Retrieval-Augmented Generation (RAG)?",
            "Explain the workflow of this University Academic Assistant.",
            "What is the role of embeddings in this project?",
            "Why is ChromaDB used in this project?",
            "What is the role of the local language model?",
            "Explain the complete query-processing pipeline.",
            "What are the benefits of running a local LLM?",
            "What are the limitations of a document-based RAG system?",
        ],
    },
}

QUICK_ACTIONS = [
    ("📚", "Explore syllabus", "List the units and topics in the syllabus document."),
    ("📝", "Prepare for exams", "Prepare important exam questions from my syllabus."),
    ("📄", "Find paper questions", "Organise available questions unit-wise."),
    ("📢", "Review notices", "Summarise the important points in the available notices."),
]

FAQ_ITEMS = [
    (
        "How does this assistant answer questions?",
        "It sends your question to the FastAPI backend. The RAG pipeline retrieves relevant "
        "document chunks from the vector database and asks the local language model to answer "
        "using the retrieved context.",
    ),
    (
        "Does a listed source prove that the answer is in that file?",
        "No. A source is a retrieved reference candidate. The answer may still be absent from "
        "the retrieved text, so check the answer and the source document.",
    ),
    (
        "Can it answer from documents that are not indexed?",
        "No. A document must be ingested into the vector database before the RAG retriever "
        "can use its content.",
    ),
    (
        "Does the frontend upload or index PDFs?",
        "This frontend currently sends questions to the existing /chat API. PDF ingestion "
        "is handled separately by the backend ingestion workflow.",
    ),
]
