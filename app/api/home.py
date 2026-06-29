from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


@router.get("/", include_in_schema=False)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")