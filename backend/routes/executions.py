from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import Session
from models import TestExecution, SuiteExecution, TestCase, TestSuite, ProjectMember

executions_bp = Blueprint('executions', __name__)


def check_project_permission(session, user_id, project_id, required_roles=None):
    membership = session.query(ProjectMember).filter_by(
        user_id=user_id,
        project_id=project_id
    ).first()
    if not membership:
        return False
    if required_roles and membership.role not in required_roles:
        return False
    return True


@executions_bp.route('', methods=['GET'])
@jwt_required()
def list_executions():
    case_id = request.args.get('case_id', type=int)
    if not case_id:
        return jsonify({'error': '缺少 case_id'}), 400

    current_user_id = get_jwt_identity()
    session = Session()

    try:
        case = session.query(TestCase).get(case_id)
        if not case:
            return jsonify({'error': '用例不存在'}), 404

        if not check_project_permission(session, current_user_id, case.project_id):
            return jsonify({'error': '无权限'}), 403

        executions = session.query(TestExecution).filter_by(case_id=case_id).order_by(TestExecution.created_at.desc()).all()
        return jsonify([e.to_dict() for e in executions]), 200
    finally:
        session.close()


@executions_bp.route('', methods=['POST'])
@jwt_required()
def create_execution():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        case_id = data.get('case_id')
        if not case_id:
            return jsonify({'error': '缺少 case_id'}), 400

        case = session.query(TestCase).get(case_id)
        if not case:
            return jsonify({'error': '用例不存在'}), 404

        if not check_project_permission(session, current_user_id, case.project_id):
            return jsonify({'error': '无权限'}), 403

        execution = TestExecution(
            case_id=case_id,
            suite_execution_id=data.get('suite_execution_id'),
            executor_id=current_user_id,
            status=data.get('status', 'pending'),
            environment=data.get('environment')
        )

        session.add(execution)
        session.commit()

        return jsonify(execution.to_dict()), 201
    finally:
        session.close()


@executions_bp.route('/<int:execution_id>', methods=['GET'])
@jwt_required()
def get_execution(execution_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        execution = session.query(TestExecution).get(execution_id)
        if not execution:
            return jsonify({'error': '执行记录不存在'}), 404

        case = session.query(TestCase).get(execution.case_id)
        if not check_project_permission(session, current_user_id, case.project_id):
            return jsonify({'error': '无权限'}), 403

        return jsonify(execution.to_dict()), 200
    finally:
        session.close()


@executions_bp.route('/<int:execution_id>', methods=['PUT'])
@jwt_required()
def update_execution(execution_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        execution = session.query(TestExecution).get(execution_id)
        if not execution:
            return jsonify({'error': '执行记录不存在'}), 404

        case = session.query(TestCase).get(execution.case_id)
        if not check_project_permission(session, current_user_id, case.project_id):
            return jsonify({'error': '无权限'}), 403

        if 'status' in data:
            execution.status = data['status']
            if data['status'] == 'running' and not execution.started_at:
                execution.started_at = datetime.utcnow()
            elif data['status'] in ['passed', 'failed', 'blocked', 'skipped']:
                execution.completed_at = datetime.utcnow()
                if execution.started_at:
                    execution.duration = int((execution.completed_at - execution.started_at).total_seconds())

        if 'actual_result' in data:
            execution.actual_result = data['actual_result']
        if 'failure_reason' in data:
            execution.failure_reason = data['failure_reason']
        if 'screenshots' in data:
            execution.screenshots = data['screenshots']
        if 'logs' in data:
            execution.logs = data['logs']
        if 'environment' in data:
            execution.environment = data['environment']

        session.commit()
        return jsonify(execution.to_dict()), 200
    finally:
        session.close()


@executions_bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_execute():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        case_ids = data.get('case_ids', [])
        status = data.get('status')
        environment = data.get('environment')

        if not case_ids or not status:
            return jsonify({'error': '缺少 case_ids 或 status'}), 400

        executions = []
        for case_id in case_ids:
            case = session.query(TestCase).get(case_id)
            if not case or not check_project_permission(session, current_user_id, case.project_id):
                continue

            execution = TestExecution(
                case_id=case_id,
                executor_id=current_user_id,
                status=status,
                environment=environment
            )
            session.add(execution)
            executions.append(execution)

        session.commit()
        return jsonify([e.to_dict() for e in executions]), 201
    finally:
        session.close()


@executions_bp.route('/suite-executions', methods=['GET'])
@jwt_required()
def list_suite_executions():
    project_id = request.args.get('project_id', type=int)
    if not project_id:
        return jsonify({'error': '缺少 project_id'}), 400

    current_user_id = get_jwt_identity()
    session = Session()

    try:
        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        executions = session.query(SuiteExecution).filter_by(project_id=project_id).order_by(SuiteExecution.created_at.desc()).all()
        return jsonify([e.to_dict() for e in executions]), 200
    finally:
        session.close()


@executions_bp.route('/suite-executions', methods=['POST'])
@jwt_required()
def create_suite_execution():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        project_id = data.get('project_id')
        suite_id = data.get('suite_id')

        if not project_id or not suite_id:
            return jsonify({'error': '缺少 project_id 或 suite_id'}), 400

        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        suite = session.query(TestSuite).get(suite_id)
        if not suite:
            return jsonify({'error': '套件不存在'}), 404

        cases = session.query(TestCase).filter_by(suite_id=suite_id, is_deleted=False).all()

        suite_execution = SuiteExecution(
            name=data.get('name', f"{suite.name} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"),
            project_id=project_id,
            suite_id=suite_id,
            executor_id=current_user_id,
            environment=data.get('environment'),
            total_count=len(cases)
        )

        session.add(suite_execution)
        session.flush()

        for case in cases:
            execution = TestExecution(
                case_id=case.id,
                suite_execution_id=suite_execution.id,
                executor_id=current_user_id,
                status='pending',
                environment=data.get('environment')
            )
            session.add(execution)

        session.commit()

        return jsonify(suite_execution.to_dict()), 201
    finally:
        session.close()


@executions_bp.route('/suite-executions/<int:suite_exec_id>', methods=['GET'])
@jwt_required()
def get_suite_execution(suite_exec_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        suite_exec = session.query(SuiteExecution).get(suite_exec_id)
        if not suite_exec:
            return jsonify({'error': '套件执行不存在'}), 404

        if not check_project_permission(session, current_user_id, suite_exec.project_id):
            return jsonify({'error': '无权限'}), 403

        return jsonify(suite_exec.to_dict()), 200
    finally:
        session.close()
