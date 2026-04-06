from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import Session
from models import Project, ProjectMember, User

projects_bp = Blueprint('projects', __name__)


@projects_bp.route('', methods=['GET'])
@jwt_required()
def list_projects():
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        memberships = session.query(ProjectMember).filter_by(user_id=current_user_id).all()
        project_ids = [m.project_id for m in memberships]

        projects = session.query(Project).filter(
            Project.id.in_(project_ids),
            Project.is_deleted == False
        ).all()

        return jsonify([p.to_dict() for p in projects]), 200
    finally:
        session.close()


@projects_bp.route('', methods=['POST'])
@jwt_required()
def create_project():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        if not data.get('name') or not data.get('key'):
            return jsonify({'error': '项目名称和 Key 不能为空'}), 400

        if session.query(Project).filter_by(name=data['name']).first():
            return jsonify({'error': '项目名称已存在'}), 400

        if session.query(Project).filter_by(key=data['key'].upper()).first():
            return jsonify({'error': '项目 Key 已存在'}), 400

        project = Project(
            name=data['name'],
            key=data['key'].upper(),
            description=data.get('description'),
            owner_id=current_user_id
        )

        session.add(project)
        session.flush()

        member = ProjectMember(
            user_id=current_user_id,
            project_id=project.id,
            role='admin'
        )
        session.add(member)
        session.commit()

        return jsonify(project.to_dict()), 201
    finally:
        session.close()


@projects_bp.route('/<int:project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        membership = session.query(ProjectMember).filter_by(
            user_id=current_user_id,
            project_id=project_id
        ).first()

        if not membership:
            return jsonify({'error': '无权限访问该项目'}), 403

        project = session.query(Project).get(project_id)
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        return jsonify(project.to_dict()), 200
    finally:
        session.close()


@projects_bp.route('/<int:project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        membership = session.query(ProjectMember).filter_by(
            user_id=current_user_id,
            project_id=project_id,
            role='admin'
        ).first()

        if not membership:
            return jsonify({'error': '需要管理员权限'}), 403

        project = session.query(Project).get(project_id)
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        if 'name' in data:
            project.name = data['name']
        if 'description' in data:
            project.description = data['description']
        if 'status' in data:
            project.status = data['status']

        session.commit()
        return jsonify(project.to_dict()), 200
    finally:
        session.close()


@projects_bp.route('/<int:project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        project = session.query(Project).get(project_id)
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        if project.owner_id != current_user_id:
            user = session.query(User).get(current_user_id)
            if user.role != 'admin':
                return jsonify({'error': '需要所有者或管理员权限'}), 403

        project.is_deleted = True
        session.commit()

        return jsonify({'message': '删除成功'}), 200
    finally:
        session.close()


@projects_bp.route('/<int:project_id>/members', methods=['GET'])
@jwt_required()
def list_members(project_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        membership = session.query(ProjectMember).filter_by(
            user_id=current_user_id,
            project_id=project_id
        ).first()

        if not membership:
            return jsonify({'error': '无权限'}), 403

        members = session.query(ProjectMember).filter_by(project_id=project_id).all()
        return jsonify([m.to_dict() for m in members]), 200
    finally:
        session.close()


@projects_bp.route('/<int:project_id>/members', methods=['POST'])
@jwt_required()
def add_member(project_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        membership = session.query(ProjectMember).filter_by(
            user_id=current_user_id,
            project_id=project_id,
            role='admin'
        ).first()

        if not membership:
            return jsonify({'error': '需要管理员权限'}), 403

        username = data.get('username')
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'error': '用户不存在'}), 404

        existing = session.query(ProjectMember).filter_by(
            user_id=user.id,
            project_id=project_id
        ).first()

        if existing:
            return jsonify({'error': '用户已是项目成员'}), 400

        member = ProjectMember(
            user_id=user.id,
            project_id=project_id,
            role=data.get('role', 'viewer')
        )

        session.add(member)
        session.commit()

        return jsonify(member.to_dict()), 201
    finally:
        session.close()


@projects_bp.route('/<int:project_id>/members/<int:user_id>', methods=['DELETE'])
@jwt_required()
def remove_member(project_id, user_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        membership = session.query(ProjectMember).filter_by(
            user_id=current_user_id,
            project_id=project_id,
            role='admin'
        ).first()

        if not membership:
            return jsonify({'error': '需要管理员权限'}), 403

        member = session.query(ProjectMember).filter_by(
            user_id=user_id,
            project_id=project_id
        ).first()

        if not member:
            return jsonify({'error': '成员不存在'}), 404

        session.delete(member)
        session.commit()

        return jsonify({'message': '移除成功'}), 200
    finally:
        session.close()
