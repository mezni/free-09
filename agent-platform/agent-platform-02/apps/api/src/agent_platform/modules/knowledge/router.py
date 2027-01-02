from fastapi import APIRouter, HTTPException, Request

from agent_platform.modules.knowledge.schemas import KnowledgeSummary

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("", response_model=list[KnowledgeSummary])
def list_knowledge(request: Request):
    return request.app.state.knowledge_registry_service.list_knowledge()


@router.get("/{knowledge_id}", response_model=KnowledgeSummary)
def get_knowledge(knowledge_id: str, request: Request):
    item = request.app.state.knowledge_registry_service.get_knowledge(knowledge_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Knowledge domain not found")
    return item
