from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import Session
from models import TestSuite, ProjectMember

suites_bp = Blueprint('suites', __name__)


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


@suites_bp.route('', methods=['GET'])
@jwt_required()
def list_suites():
    project_id = request.args.get('project_id', type=int)
    if not project_id:
        return jsonify({'error': '缺少 project_id'}), 400

    current_user_id = get_jwt_identity()
    session = Session()

    try:
        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        suites = session.query(TestSuite).filter_by(project_id=project_id).all()
        return jsonify([s.to_dict() for s in suites]), 200
    finally:
        session.close()


@suites_bp.route('', methods=['POST'])
@jwt_required()
def create_suite():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        project_id = data.get('project_id')
        if not project_id:
            return jsonify({'error': '缺少 project_id'}), 400

        if not check_project_permission(session, current_user_id, project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        suite = TestSuite(
            name=data.get('name'),
            project_id=project_id,
            module_id=data.get('module_id'),
            description=data.get('description'),
            created_by_id=current_user_id
        )

        session.add(suite)
        session.commit()

        return jsonify(suite.to_dict()), 201
    finally:
        session.close()


@suites_bp.route('/<int:suite_id>', methods=['GET'])
@jwt_required()
def get_suite(suite_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        suite = session.query(TestSuite).get(suite_id)
        if not suite:
            return jsonify({'error': '套件不存在'}), 404

        if not check_project_permission(session, current_user_id, suite.project_id):
            return jsonify({'error': '无权限'}), 403

        return jsonify(suite.to_dict()), 200
    finally:
        session.close()


@suites_bp.route('/<int:suite_id>', methods=['PUT'])
@jwt_required()
def update_suite(suite_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        suite = session.query(TestSuite).get(suite_id)
        if not suite:
            return jsonify({'error': '套件不存在'}), 404

        if not check_project_permission(session, current_user_id, suite.project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        if 'name' in data:
            suite.name = data['name']
        if 'description' in data:
            suite.description = data['description']
        if 'module_id' in data:
            suite.module_id = data['module_id']

        session.commit()
        return jsonify(suite.to_dict()), 200
    finally:
        session.close()


@suites_bp.route('/<int:suite_id>', methods=['DELETE'])
@jwt_required()
def delete_suite(suite_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        suite = session.query(TestSuite).get(suite_id)
        if not suite:
            return jsonify({'error': '套件不存在'}), 404

        if not check_project_permission(session, current_user_id, suite.project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        session.delete(suite)
        session.commit()

        return jsonify({'message': '删除成功'}), 200
    finally:
        session.close()
