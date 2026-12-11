from fastapi import APIRouter, Depends

from controllers import admin_controller as ctl
from controllers import catalog_controller as cat
from models.schemas import ActivityIn, ProfessionIn, QuestionIn, RoleIn
from services.auth_service import require_admin

router = APIRouter(prefix="/api/admin", tags=["Admin (UC10–UC13)"], dependencies=[Depends(require_admin)])


@router.get("/users")
def users():
    return ctl.list_users()


@router.put("/users/{uid}/role")
def role(uid: int, body: RoleIn, admin: dict = Depends(require_admin)):
    return ctl.set_role(admin, uid, body.role)


@router.delete("/users/{uid}")
def delete_user(uid: int, admin: dict = Depends(require_admin)):
    return ctl.delete_user(admin, uid)


@router.get("/professions")
def professions():
    return cat.professions()


@router.post("/professions")
def create_profession(body: ProfessionIn):
    return ctl.save_profession(body)


@router.put("/professions/{pid}")
def update_profession(pid: int, body: ProfessionIn):
    return ctl.save_profession(body, pid)


@router.delete("/professions/{pid}")
def delete_profession(pid: int):
    return ctl.delete_row("professions", pid)


@router.post("/questions")
def add_question(body: QuestionIn):
    return ctl.add_question(body)


@router.delete("/questions/{qid}")
def delete_question(qid: int):
    return ctl.delete_row("questions", qid)


@router.get("/activities")
def activities():
    return cat.activities()


@router.post("/activities")
def add_activity(body: ActivityIn):
    return ctl.add_activity(body)


@router.delete("/activities/{aid}")
def delete_activity(aid: int):
    return ctl.delete_row("activities", aid)
