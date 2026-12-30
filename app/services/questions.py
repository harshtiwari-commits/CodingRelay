import asyncio
import json
from pathlib import Path

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.errors import NotEmpty, NotFound
from app.models import Question, TestCase

SAMPLES_FILE = Path(__file__).resolve().parent.parent / "samples" / "questions.json"
_samples_lock = asyncio.Lock()


async def questions_by_difficulty(session: AsyncSession, difficulty: str) -> list[Question]:
    res = await session.execute(
        select(Question)
        .where(Question.difficulty == difficulty)
        .options(selectinload(Question.test_cases))
        .order_by(Question.id)
    )
    return list(res.scalars().all())


async def create_question(
    session: AsyncSession, text: str, difficulty: str, set_: int, cases: list
) -> None:
    q = Question(question=text, set=set_, difficulty=difficulty)
    session.add(q)
    await session.flush()
    for c in cases:
        session.add(TestCase(input=c.input, output=c.output, question_id=q.id))
    await session.commit()


async def load_samples(session: AsyncSession) -> int:
    async with _samples_lock:
        count = await session.scalar(select(func.count()).select_from(Question))
        if count:
            raise NotEmpty("questions already exist")
        data = json.loads(SAMPLES_FILE.read_text(encoding="utf-8"))
        for item in data:
            q = Question(
                question=item["question"],
                set=int(item.get("set") or 1),
                difficulty=item["difficulty"],
            )
            session.add(q)
            await session.flush()
            for tc in item.get("testCaseId", []):
                session.add(
                    TestCase(
                        input=str(tc.get("input", "")),
                        output=str(tc.get("output", "")),
                        question_id=q.id,
                    )
                )
        await session.commit()
        return len(data)


async def delete_question(session: AsyncSession, qid: int) -> None:
    await session.execute(delete(TestCase).where(TestCase.question_id == qid))
    res = await session.execute(delete(Question).where(Question.id == qid))
    await session.commit()
    if res.rowcount == 0:
        raise NotFound("not found")


async def test_cases_for(session: AsyncSession, qid: int) -> list[TestCase]:
    res = await session.execute(
        select(TestCase).where(TestCase.question_id == qid).order_by(TestCase.id)
    )
    return list(res.scalars().all())


async def all_test_cases(session: AsyncSession) -> list[TestCase]:
    res = await session.execute(select(TestCase).order_by(TestCase.id))
    return list(res.scalars().all())


async def create_test_case(session: AsyncSession, input_: str, output: str, qid: int) -> None:
    if await session.get(Question, qid) is None:
        raise NotFound("not found")
    session.add(TestCase(input=input_, output=output, question_id=qid))
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise NotFound("not found") from None
