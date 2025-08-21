from fastapi import APIRouter, Depends
from uuid import UUID
from typing import List, Dict, Any

from ...dependencies import get_current_user_id

router = APIRouter()


@router.get("/")
async def list_templates(
    user_id: UUID = Depends(get_current_user_id),
) -> List[Dict[str, Any]]:
    # TODO: Implement template listing using query handlers
    return [
        {
            "id": "template-001",
            "name": "Professional",
            "description": "Clean, professional layout",
            "preview_url": "/templates/professional/preview.png",
        }
    ]


@router.get("/{template_id}")
async def get_template(
    template_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
) -> Dict[str, Any]:
    # TODO: Implement template retrieval using query handlers
    return {
        "id": str(template_id),
        "name": "Professional",
        "structure": {"sections": []},
        "styles": {"font": "Arial", "color": "#000000"},
    }
