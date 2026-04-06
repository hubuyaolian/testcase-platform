from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship, backref
from database import Base
import bcrypt

class User(Base):
    __tablename__ = 'tb_users'

    id = Column(Integer, primary_key=True)
    username = Column(String(32), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    phone = Column(String(20), nullable=True)
    role = Column(String(20), default='member')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)

    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Project(Base):
    __tablename__ = 'tb_projects'

    id = Column(Integer, primary_key=True)
    name = Column(String(200), unique=True, nullable=False)
    key = Column(String(10), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(20), default='active')
    owner_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)

    owner = relationship('User', backref='owned_projects')

    def to_dict(self):
        from models import TestCase, ProjectMember
        case_count = 0
        try:
            case_count = TestCase.query.filter_by(project_id=self.id, is_deleted=False).count()
        except:
            pass
        
        member_count = 0
        members = []
        try:
            members_list = ProjectMember.query.filter_by(project_id=self.id).all()
            member_count = len(members_list)
            members = [m.to_dict() for m in members_list]
        except:
            pass
        
        return {
            'id': self.id,
            'name': self.name,
            'key': self.key,
            'description': self.description,
            'status': self.status,
            'owner_id': self.owner_id,
            'owner': self.owner.username if self.owner else None,
            'case_count': case_count,
            'member_count': member_count,
            'members': members,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class ProjectMember(Base):
    __tablename__ = 'tb_project_members'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    project_id = Column(Integer, ForeignKey('tb_projects.id'), nullable=False)
    role = Column(String(20), default='viewer')
    joined_at = Column(DateTime, default=datetime.utcnow)

    user = relationship('User', backref='project_memberships')
    project = relationship('Project', backref=backref('members', lazy='dynamic'))

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user': self.user.to_dict() if self.user else None,
            'project_id': self.project_id,
            'role': self.role,
            'joined_at': self.joined_at.isoformat() if self.joined_at else None,
        }


class Module(Base):
    __tablename__ = 'tb_modules'

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('tb_projects.id'), nullable=False)
    parent_id = Column(Integer, ForeignKey('tb_modules.id'), nullable=True)
    name = Column(String(200), nullable=False)
    type = Column(String(20), default='module')
    sort_order = Column(Integer, default=0)
    created_by_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship('Project', backref='modules')
    parent = relationship('Module', remote_side=[id], backref='children')
    created_by = relationship('User', backref='created_modules')

    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'parent_id': self.parent_id,
            'name': self.name,
            'type': self.type,
            'sort_order': self.sort_order,
            'created_by_id': self.created_by_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class TestSuite(Base):
    __tablename__ = 'tb_test_suites'

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    project_id = Column(Integer, ForeignKey('tb_projects.id'), nullable=False)
    module_id = Column(Integer, ForeignKey('tb_modules.id'), nullable=True)
    description = Column(Text, nullable=True)
    created_by_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship('Project', backref='suites')
    module = relationship('Module', backref='suites')
    created_by = relationship('User', backref='created_suites')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'project_id': self.project_id,
            'module_id': self.module_id,
            'description': self.description,
            'created_by_id': self.created_by_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class TestCase(Base):
    __tablename__ = 'tb_test_cases'

    id = Column(Integer, primary_key=True)
    case_no = Column(String(50), unique=True, nullable=False)
    title = Column(String(500), nullable=False)
    project_id = Column(Integer, ForeignKey('tb_projects.id'), nullable=False)
    module_id = Column(Integer, ForeignKey('tb_modules.id'), nullable=True)
    suite_id = Column(Integer, ForeignKey('tb_test_suites.id'), nullable=True)
    priority = Column(String(5), default='P2')
    status = Column(String(20), default='draft')
    preconditions = Column(Text, nullable=True)
    test_steps = Column(JSON, nullable=True)
    test_data = Column(JSON, nullable=True)
    tags = Column(JSON, nullable=True)
    created_by_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    updated_by_id = Column(Integer, ForeignKey('tb_users.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)

    project = relationship('Project', backref=backref('test_cases', lazy='dynamic'))
    module = relationship('Module', backref='test_cases')
    suite = relationship('TestSuite', backref='test_cases')
    created_by = relationship('User', foreign_keys=[created_by_id], backref='created_cases')
    updated_by = relationship('User', foreign_keys=[updated_by_id])

    def to_dict(self):
        return {
            'id': self.id,
            'case_no': self.case_no,
            'title': self.title,
            'project_id': self.project_id,
            'module_id': self.module_id,
            'suite_id': self.suite_id,
            'priority': self.priority,
            'status': self.status,
            'preconditions': self.preconditions,
            'test_steps': self.test_steps,
            'test_data': self.test_data,
            'tags': self.tags,
            'created_by_id': self.created_by_id,
            'updated_by_id': self.updated_by_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class TestExecution(Base):
    __tablename__ = 'tb_test_executions'

    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey('tb_test_cases.id'), nullable=False)
    suite_execution_id = Column(Integer, ForeignKey('tb_suite_executions.id'), nullable=True)
    executor_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    status = Column(String(20), default='pending')
    environment = Column(String(20), nullable=True)
    actual_result = Column(Text, nullable=True)
    failure_reason = Column(Text, nullable=True)
    screenshots = Column(JSON, nullable=True)
    logs = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    case = relationship('TestCase', backref='executions')
    executor = relationship('User', backref='executions')
    suite_execution = relationship('SuiteExecution', backref='executions')

    def to_dict(self):
        return {
            'id': self.id,
            'case_id': self.case_id,
            'suite_execution_id': self.suite_execution_id,
            'executor_id': self.executor_id,
            'status': self.status,
            'environment': self.environment,
            'actual_result': self.actual_result,
            'failure_reason': self.failure_reason,
            'screenshots': self.screenshots,
            'logs': self.logs,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'duration': self.duration,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class SuiteExecution(Base):
    __tablename__ = 'tb_suite_executions'

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    project_id = Column(Integer, ForeignKey('tb_projects.id'), nullable=False)
    suite_id = Column(Integer, ForeignKey('tb_test_suites.id'), nullable=True)
    executor_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    environment = Column(String(20), nullable=True)
    total_count = Column(Integer, default=0)
    passed_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    blocked_count = Column(Integer, default=0)
    skipped_count = Column(Integer, default=0)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship('Project', backref='suite_executions')
    suite = relationship('TestSuite', backref='executions')
    executor = relationship('User', backref='suite_executions')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'project_id': self.project_id,
            'suite_id': self.suite_id,
            'executor_id': self.executor_id,
            'environment': self.environment,
            'total_count': self.total_count,
            'passed_count': self.passed_count,
            'failed_count': self.failed_count,
            'blocked_count': self.blocked_count,
            'skipped_count': self.skipped_count,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'duration': self.duration,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class TestReport(Base):
    __tablename__ = 'tb_test_reports'

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    type = Column(String(20), nullable=False)
    project_id = Column(Integer, ForeignKey('tb_projects.id'), nullable=False)
    suite_execution_id = Column(Integer, ForeignKey('tb_suite_executions.id'), nullable=True)
    content = Column(JSON, nullable=False)
    summary = Column(JSON, nullable=True)
    generated_by_id = Column(Integer, ForeignKey('tb_users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

    project = relationship('Project', backref='reports')
    suite_execution = relationship('SuiteExecution', backref='report')
    generated_by = relationship('User', backref='generated_reports')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'project_id': self.project_id,
            'suite_execution_id': self.suite_execution_id,
            'content': self.content,
            'summary': self.summary,
            'generated_by_id': self.generated_by_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
        }
