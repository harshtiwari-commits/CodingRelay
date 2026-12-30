from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request
from fastapi.responses import JSONResponse

from app.core import security
from app.core.database import get_session
from app.core.responses import bad_request, fail, fail_err, ok
from app.core.security import require_admin
from app.schemas import QuestionCreate, QuestionOut, TestCaseCreate, TestCaseOut
from app.services import questions as question_service
from app.services import timer as timer_service

router = APIRouter(prefix="/questions")

DIFFICULTIES = ("easy", "medium", "hard")


async def participant_allowed(request: Request, session) -> bool | JSONResponse:
    if security.is_admin(request):
        return True
    if not await timer_service.round_running(session):
        return fail(403, "The event is not running")
    return True


@router.get("/getQuestionsByDifficulty", response_model=list[QuestionOut])
async def get_questions_by_difficulty(
    request: Request, session=Depends(get_session), difficulty: str = ""
):
    allowed = await participant_allowed(request, session)
    if allowed is not True:
        return allowed
    questions = await question_service.questions_by_difficulty(session, difficulty)
    if not security.is_admin(request):
        for q in questions:
            if len(q.test_cases) > timer_service.VISIBLE_TEST_CASES:
                q.test_cases = q.test_cases[: timer_service.VISIBLE_TEST_CASES]
    return questions


@router.get("/{qid}/testCases", response_model=list[TestCaseOut])
async def reveal_test_cases(
    qid: Annotated[int, Path(ge=0)], request: Request, session=Depends(get_session)
):
    allowed = await participant_allowed(request, session)
    if allowed is not True:
        return allowed
    return await question_service.test_cases_for(session, qid)


@router.post("/createQuestion", dependencies=[Depends(require_admin)])
async def create_question(body: QuestionCreate, session=Depends(get_session)):
    text = body.question.strip()
    if not text or body.difficulty not in DIFFICULTIES:
        return bad_request(
            "Failed to create question",
            "question text and a difficulty of easy, medium or hard are required",
        )
    set_ = body.set if body.set != 0 else 1
    try:
        await question_service.create_question(session, text, body.difficulty, set_, body.test_cases)
    except Exception as e:
        return fail_err("Failed to create question", e)
    return ok("Successfully created question", text)


@router.delete("/deleteQuestion/{qid}", dependencies=[Depends(require_admin)])
async def delete_question(qid: Annotated[int, Path(ge=0)], session=Depends(get_session)):
    try:
        await question_service.delete_question(session, qid)
    except Exception as e:
        return fail_err("Failed to delete question", e)
    return ok("Successfully deleted question", str(qid))


@router.post("/loadSamples", dependencies=[Depends(require_admin)])
async def load_samples(session=Depends(get_session)):
    try:
        count = await question_service.load_samples(session)
    except Exception as e:
        return fail_err("Failed to load sample questions", e)
    return ok("Successfully loaded sample questions", str(count))


@router.post("/createTestCase", dependencies=[Depends(require_admin)])
async def create_test_case(body: TestCaseCreate, session=Depends(get_session)):
    try:
        await question_service.create_test_case(
            session, body.input, body.output, body.question_id
        )
    except Exception as e:
        return fail_err("Failed to create test case", e)
    return ok("Successfully created test case", body.input)


@router.get("/getAllTestCases", response_model=list[TestCaseOut], dependencies=[Depends(require_admin)])
async def get_all_test_cases(session=Depends(get_session)):
    return await question_service.all_test_cases(session)
