
"""
EduSaathi API Server

Connects the React student application to the
EduSaathi multi-agent system through FastAPI.
"""

from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google.genai import types

from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService

from edusaathi_agent.agent import root_agent
from edusaathi_agent.config.settings import (
    APP_NAME,
    AGENT_DIR,
    FRAMEWORK_ID,
    FRAMEWORK_VERSION,
    TOTAL_PARAMETERS,
)
from edusaathi_agent.framework.parameters import (
    PARAMETERS,
    get_all_parameters,
    get_parameters_by_category,
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

SESSION_DB_PATH = AGENT_DIR / "memory" / "adk_sessions.db"

SESSION_DB_URL = (
    f"sqlite+aiosqlite:///{SESSION_DB_PATH}"
)

runner = None
session_service = None


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1)
    message: str = Field(min_length=1)
    session_id: str | None = None


# --------------------------------------------------
# APPLICATION LIFESPAN
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    global runner, session_service

    session_service = DatabaseSessionService(
        db_url=SESSION_DB_URL
    )

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    print("EduSaathi API initialized.")

    yield

    runner = None
    session_service = None


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="EduSaathi API",
    description=(
        "API connecting the EduSaathi student application "
        "to its AI agent system."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# Development CORS configuration.
# Restrict allowed origins before production deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/")
async def home():
    return {
        "application": "EduSaathi",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": APP_NAME,
        "agent": root_agent.name,
        "database": "configured",
    }


# --------------------------------------------------
# OFFICIAL FRAMEWORK ENDPOINTS
# --------------------------------------------------

@app.get("/framework")
async def framework():
    parameters = get_all_parameters()

    return {
        "status": "success",
        "framework_id": FRAMEWORK_ID,
        "framework_version": FRAMEWORK_VERSION,
        "total_parameters": TOTAL_PARAMETERS,
        "parameters": list(parameters.values()),
    }


@app.get("/framework/category/{category_code}")
async def framework_category(category_code: str):
    category_code = category_code.strip().upper()

    if (
        len(category_code) != 1
        or category_code not in "ABCDEFGH"
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid category. Use A through H.",
        )

    parameters = get_parameters_by_category(
        category_code
    )

    return {
        "status": "success",
        "framework_id": FRAMEWORK_ID,
        "framework_version": FRAMEWORK_VERSION,
        "category": category_code,
        "total_parameters": len(parameters),
        "parameters": list(parameters.values()),
    }


# --------------------------------------------------
# STUDENT CONVERSATION ENDPOINT
# --------------------------------------------------

@app.post("/chat")
async def chat(request: ChatRequest):

    if runner is None or session_service is None:
        raise HTTPException(
            status_code=503,
            detail="EduSaathi agent is not initialized.",
        )

    user_id = request.user_id.strip()
    message = request.message.strip()

    if not user_id or not message:
        raise HTTPException(
            status_code=400,
            detail="User ID and message are required.",
        )

    # Reuse an existing session or create a new one.
    if request.session_id:

        session = await session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=request.session_id,
        )

        if session is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation session not found.",
            )

    else:

        session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
        )

    # Convert the student's message into ADK format.
    user_message = types.Content(
        role="user",
        parts=[
            types.Part(text=message)
        ],
    )

    # Run the root agent.
    final_response_parts = []

    try:

        async for event in runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=user_message,
        ):

            # Only collect final student-facing responses.
            if event.is_final_response():

                if event.content and event.content.parts:

                    for part in event.content.parts:

                        if part.text:
                            final_response_parts.append(
                                part.text
                            )

    except Exception as error:

        print("Agent execution error:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="EduSaathi could not process the message.",
        )

    response_text = "\n".join(
        final_response_parts
    ).strip()

    if not response_text:
        response_text = (
            "I couldn't generate a response. "
            "Please try again."
        )

    return {
        "status": "success",
        "user_id": user_id,
        "session_id": session.id,
        "response": response_text,
    }
