import pytest
from datetime import datetime, date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.app.database.base import Base
from src.app.services.task_service import TaskService
from src.app.models.task import TaskStatus, TaskPriority

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@pytest.fixture
def task_service(db_session):
    return TaskService(db_session)

def test_create_task(task_service):
    task = task_service.create_task(
        title="Test Task",
        due_date=datetime.now(),
        description="Test Description"
    )
    assert task.id is not None
    assert task.title == "Test Task"
    assert task.status == TaskStatus.TODO

def test_get_tasks_filtering(task_service):
    today = date.today()
    task_service.create_task("Task 1", datetime.combine(today, datetime.min.time()))
    task_service.create_task("Task 2", datetime.combine(today, datetime.min.time()))
    
    tasks = task_service.get_tasks(selected_date=today)
    assert len(tasks) == 2

def test_update_task_status(task_service):
    task = task_service.create_task("To be done", datetime.now())
    updated_task = task_service.update_task(task.id, status=TaskStatus.DONE)
    assert updated_task.status == TaskStatus.DONE
    assert updated_task.is_completed is True

def test_delete_task(task_service):
    task = task_service.create_task("To be deleted", datetime.now())
    result = task_service.delete_task(task.id)
    assert result is True
    assert task_service.get_task(task.id) is None
