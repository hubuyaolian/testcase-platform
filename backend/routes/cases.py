from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import Session
from models import TestCase, ProjectMember, Project

cases_bp = Blueprint('cases', __name__)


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


def generate_case_no(session, project_key):
    today = datetime.now().strftime('%Y%m%d')
    prefix = f"{project_key}-{today}-"

    last_case = session.query(TestCase).filter(
        TestCase.case_no.like(f"{prefix}%")
    ).order_by(TestCase.case_no.desc()).first()

    if last_case:
        last_seq = int(last_case.case_no.split('-')[-1])
        seq = last_seq + 1
    else:
        seq = 1

    return f"{prefix}{seq:03d}"


@cases_bp.route('', methods=['GET'])
@jwt_required()
def list_cases():
    project_id = request.args.get('project_id', type=int)
    if not project_id:
        return jsonify({'error': '缺少 project_id'}), 400

    current_user_id = get_jwt_identity()
    session = Session()

    try:
        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        query = session.query(TestCase).filter_by(project_id=project_id, is_deleted=False)

        module_id = request.args.get('module_id', type=int)
        if module_id:
            query = query.filter_by(module_id=module_id)

        suite_id = request.args.get('suite_id', type=int)
        if suite_id:
            query = query.filter_by(suite_id=suite_id)

        priority = request.args.get('priority')
        if priority:
            query = query.filter_by(priority=priority)

        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)

        keyword = request.args.get('keyword')
        if keyword:
            query = query.filter(TestCase.title.contains(keyword))

        order_by = request.args.get('order_by', 'created_at')
        order_dir = request.args.get('order_dir', 'desc')

        if order_dir == 'desc':
            query = query.order_by(getattr(TestCase, order_by).desc())
        else:
            query = query.order_by(getattr(TestCase, order_by).asc())

        cases = query.all()
        return jsonify([c.to_dict() for c in cases]), 200
    finally:
        session.close()


@cases_bp.route('', methods=['POST'])
@jwt_required()
def create_case():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        project_id = data.get('project_id')
        if not project_id:
            return jsonify({'error': '缺少 project_id'}), 400

        if not check_project_permission(session, current_user_id, project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        project = session.query(Project).get(project_id)
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        case_no = generate_case_no(session, project.key)

        case = TestCase(
            case_no=case_no,
            title=data.get('title'),
            project_id=project_id,
            module_id=data.get('module_id'),
            suite_id=data.get('suite_id'),
            priority=data.get('priority', 'P2'),
            status=data.get('status', 'draft'),
            preconditions=data.get('preconditions'),
            test_steps=data.get('test_steps'),
            test_data=data.get('test_data'),
            tags=data.get('tags'),
            created_by_id=current_user_id
        )

        session.add(case)
        session.commit()

        return jsonify(case.to_dict()), 201
    finally:
        session.close()


@cases_bp.route('/<int:case_id>', methods=['GET'])
@jwt_required()
def get_case(case_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        case = session.query(TestCase).get(case_id)
        if not case:
            return jsonify({'error': '用例不存在'}), 404

        if not check_project_permission(session, current_user_id, case.project_id):
            return jsonify({'error': '无权限'}), 403

        return jsonify(case.to_dict()), 200
    finally:
        session.close()


@cases_bp.route('/<int:case_id>', methods=['PUT'])
@jwt_required()
def update_case(case_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        case = session.query(TestCase).get(case_id)
        if not case:
            return jsonify({'error': '用例不存在'}), 404

        if not check_project_permission(session, current_user_id, case.project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        updatable_fields = ['title', 'module_id', 'suite_id', 'priority', 'status',
                           'preconditions', 'test_steps', 'test_data', 'tags']

        for field in updatable_fields:
            if field in data:
                setattr(case, field, data[field])

        case.updated_by_id = current_user_id
        session.commit()

        return jsonify(case.to_dict()), 200
    finally:
        session.close()


@cases_bp.route('/<int:case_id>', methods=['DELETE'])
@jwt_required()
def delete_case(case_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        case = session.query(TestCase).get(case_id)
        if not case:
            return jsonify({'error': '用例不存在'}), 404

        if not check_project_permission(session, current_user_id, case.project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        case.is_deleted = True
        session.commit()

        return jsonify({'message': '删除成功'}), 200
    finally:
        session.close()


@cases_bp.route('/bulk_delete', methods=['POST'])
@jwt_required()
def bulk_delete():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    case_ids = data.get('case_ids', [])
    session = Session()

    try:
        if not case_ids:
            return jsonify({'error': '缺少 case_ids'}), 400

        cases = session.query(TestCase).filter(TestCase.id.in_(case_ids)).all()

        for case in cases:
            if not check_project_permission(session, current_user_id, case.project_id, ['admin', 'editor']):
                return jsonify({'error': f'用例 {case.case_no} 无权限'}), 403

        for case in cases:
            case.is_deleted = True

        session.commit()
        return jsonify({'message': f'删除 {len(cases)} 条用例'}), 200
    finally:
        session.close()


@cases_bp.route('/<int:case_id>/clone', methods=['POST'])
@jwt_required()
def clone_case(case_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        original = session.query(TestCase).get(case_id)
        if not original:
            return jsonify({'error': '用例不存在'}), 404

        if not check_project_permission(session, current_user_id, original.project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        project = session.query(Project).get(original.project_id)
        new_case_no = generate_case_no(session, project.key)

        new_case = TestCase(
            case_no=new_case_no,
            title=f"{original.title} (副本)",
            project_id=original.project_id,
            module_id=original.module_id,
            suite_id=original.suite_id,
            priority=original.priority,
            status='draft',
            preconditions=original.preconditions,
            test_steps=original.test_steps,
            test_data=original.test_data if request.json.get('copy_data', False) else None,
            tags=original.tags,
            created_by_id=current_user_id
        )

        session.add(new_case)
        session.commit()

        return jsonify(new_case.to_dict()), 201
    finally:
        session.close()
