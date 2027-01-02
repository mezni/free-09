#!/usr/bin/env python3

"""
Seed Agent Platform demo data.

Creates:
- Demo user
- Demo team
- Team membership
- GitHub Issue Assistant
- Code Review Agent
- Repository Analyst
- Initial agent versions

Usage:
    cd backend
    uv run python ../scripts/seed_demo.py
"""

import asyncio
import sys
from pathlib import Path

# Add backend/src to Python path
ROOT = Path(__file__).resolve().parents[1]
BACKEND_SRC = ROOT / "backend" / "src"

sys.path.insert(0, str(BACKEND_SRC))

import pwdlib

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import SessionLocal, engine
from api.modules.identity.models import User
from api.modules.teams.models import Team, TeamMember
from api.modules.agents.models import Agent, AgentVersion


# ============================================================
# Configuration
# ============================================================

DEMO_EMAIL = "demo@agent-platform.local"
DEMO_PASSWORD = "DemoPassword123!"

TEAM_NAME = "Demo Engineering Team"

AGENTS = [
    {
        "name": "GitHub Issue Assistant",
        "description": "Analyzes repositories and creates GitHub issues.",
        "instructions": """
You are a GitHub Issue Assistant.

Your responsibilities:
1. Analyze the configured GitHub repository.
2. Identify potential bugs.
3. Read relevant source files.
4. Explain findings with evidence.
5. Propose a GitHub issue.

Never create or modify GitHub resources without
the platform policy engine authorizing the action.
""",
        "model": "auto",
        "allowed_tools": [
            "github.get_repo",
            "github.read_file",
            "github.list_issues",
            "github.create_issue",
        ],
    },
    {
        "name": "Code Review Agent",
        "description": "Reviews source code and identifies potential problems.",
        "instructions": """
You are a senior software engineer.

Review the source code and identify:
- Bugs
- Security vulnerabilities
- Performance issues
- Architecture problems
- Code quality improvements

Provide findings with file references and explanations.

Do not modify repository files.
""",
        "model": "auto",
        "allowed_tools": [
            "github.get_repo",
            "github.read_file",
        ],
    },
    {
        "name": "Repository Analyst",
        "description": "Analyzes repository structure and documentation.",
        "instructions": """
You are a repository analyst.

Analyze:
- Repository structure
- Programming languages
- Dependencies
- Architecture
- Documentation
- Potential technical debt

Return a concise technical report.
""",
        "model": "auto",
        "allowed_tools": [
            "github.get_repo",
            "github.read_file",
        ],
    },
]


# ============================================================
# Helpers
# ============================================================


async def get_or_create_user(
    session: AsyncSession,
) -> User:

    result = await session.execute(select(User).where(User.email == DEMO_EMAIL))

    user = result.scalar_one_or_none()

    if user:
        print("[OK] Demo user already exists")
        return user

    # Hash password using pwdlib
    password_hash = pwdlib.PasswordHash.recommended().hash(DEMO_PASSWORD)

    user = User(
        email=DEMO_EMAIL,
        password_hash=password_hash,
        is_active=True,
    )

    session.add(user)
    await session.flush()

    print("[CREATED] Demo user")

    return user


async def get_or_create_team(
    session: AsyncSession,
) -> Team:

    result = await session.execute(select(Team).where(Team.name == TEAM_NAME))

    team = result.scalar_one_or_none()

    if team:
        print("[OK] Demo team already exists")
        return team

    team = Team(
        name=TEAM_NAME,
    )

    session.add(team)
    await session.flush()

    print("[CREATED] Demo team")

    return team


async def ensure_membership(
    session: AsyncSession,
    user: User,
    team: Team,
) -> None:

    result = await session.execute(
        select(TeamMember).where(
            TeamMember.user_id == user.id,
            TeamMember.team_id == team.id,
        )
    )

    membership = result.scalar_one_or_none()

    if membership:
        print("[OK] Team membership already exists")
        return

    membership = TeamMember(
        user_id=user.id,
        team_id=team.id,
        role="owner",
    )

    session.add(membership)

    print("[CREATED] Team membership")


async def get_or_create_agent(
    session: AsyncSession,
    team: Team,
    config: dict,
) -> Agent:

    result = await session.execute(
        select(Agent).where(
            Agent.team_id == team.id,
            Agent.name == config["name"],
        )
    )

    agent = result.scalar_one_or_none()

    if agent:
        print(f"[OK] Agent exists: {agent.name}")
        return agent

    agent = Agent(
        team_id=team.id,
        name=config["name"],
        description=config["description"],
    )

    session.add(agent)
    await session.flush()

    print(f"[CREATED] Agent: {agent.name}")

    return agent


async def ensure_agent_version(
    session: AsyncSession,
    agent: Agent,
    config: dict,
) -> None:

    result = await session.execute(
        select(AgentVersion).where(
            AgentVersion.agent_id == agent.id,
            AgentVersion.version == 1,
        )
    )

    version = result.scalar_one_or_none()

    if version:
        print(f"[OK] Agent version exists: {agent.name}")
        return

    version = AgentVersion(
        agent_id=agent.id,
        version=1,
        instructions=config["instructions"],
        model=config["model"],
        allowed_tools=config["allowed_tools"],
    )

    session.add(version)

    print(f"[CREATED] Agent version: {agent.name}")


# ============================================================
# Main seed
# ============================================================


async def seed_demo():

    print("\n================================")
    print(" Agent Platform - Demo Seed")
    print("================================\n")

    async with SessionLocal() as session:
        try:
            async with session.begin():
                user = await get_or_create_user(session)

                team = await get_or_create_team(session)

                await ensure_membership(
                    session,
                    user,
                    team,
                )

                for config in AGENTS:
                    agent = await get_or_create_agent(
                        session,
                        team,
                        config,
                    )

                    await ensure_agent_version(
                        session,
                        agent,
                        config,
                    )

            print("\n================================")
            print(" Demo seed completed successfully")
            print("================================")

            print(f"\nLogin: {DEMO_EMAIL}")
            print(f"Password: {DEMO_PASSWORD}")
            print(f"Team: {TEAM_NAME}")

            print("\nAgents:")
            for config in AGENTS:
                print(f" - {config['name']}")

            print()

        except Exception:
            print("\n[ERROR] Demo seed failed")
            raise


if __name__ == "__main__":
    asyncio.run(seed_demo())
