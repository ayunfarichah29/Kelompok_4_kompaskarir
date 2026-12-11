from fastapi import APIRouter, Depends

from controllers import catalog_controller as cat
from controllers import student_controller as ctl
from models.schemas import AssessmentIn, ChooseIn, ProfileIn
from services.auth_service import current_user, require_student

router = APIRouter(prefix="/api", tags=["Mahasiswa (UC02–UC09)"])


@router.get("/catalog")
def catalog(_: dict = Depends(current_user)):
    return {"skills": cat.skills(), "courses": cat.courses(), "questions": cat.questions(), "professions": cat.professions()}


@router.put("/profile")
def update_profile(body: ProfileIn, user: dict = Depends(require_student)):
    return ctl.update_profile(user, body)


@router.post("/assessments")
def submit(body: AssessmentIn, user: dict = Depends(require_student)):
    return ctl.submit_assessment(user, body)


@router.get("/assessments")
def history(user: dict = Depends(require_student)):
    return ctl.history(user)


@router.get("/assessments/{aid}")
def detail(aid: int, user: dict = Depends(require_student)):
    return ctl.detail(user, aid)


@router.put("/assessments/{aid}/choice")
def choose(aid: int, body: ChooseIn, user: dict = Depends(require_student)):
    return ctl.choose(user, aid, body.profession_id)
