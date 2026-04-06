from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import Session
from models import Module, ProjectMember

modules_bp = Blueprint('modules', __name__)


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


@modules_bp.route('', methods=['GET'])
@jwt_required()
def list_modules():
    project_id = request.args.get('project_id', type=int)
    if not project_id:
        return jsonify({'error': '缺少 project_id'}), 400

    current_user_id = get_jwt_identity()
    session = Session()

    try:
        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        modules = session.query(Module).filter_by(project_id=project_id).order_by(Module.sort_order).all()
        return jsonify([m.to_dict() for m in modules]), 200
    finally:
        session.close()


@modules_bp.route('/tree', methods=['GET'])
@jwt_required()
def get_tree():
    project_id = request.args.get('project_id', type=int)
    if not project_id:
        return jsonify({'error': '缺少 project_id'}), 400

    current_user_id = get_jwt_identity()
    session = Session()

    try:
        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        modules = session.query(Module).filter_by(project_id=project_id).order_by(Module.sort_order).all()

        module_dict = {m.id: m.to_dict() for m in modules}
        root_modules = []

        for m in modules:
            if m.parent_id is None:
                root_modules.append(m.id)
            else:
                parent = module_dict.get(m.parent_id)
                if parent:
                    if 'children' not in parent:
                        parent['children'] = []
                    parent['children'].append(module_dict[m.id])

        return jsonify([module_dict[rid] for rid in root_modules]), 200
    finally:
        session.close()


@modules_bp.route('', methods=['POST'])
@jwt_required()
def create_module():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        project_id = data.get('project_id')
        if not project_id:
            return jsonify({'error': '缺少 project_id'}), 400

        if not check_project_permission(session, current_user_id, project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        module = Module(
            project_id=project_id,
            parent_id=data.get('parent_id'),
            name=data.get('name'),
            type=data.get('type', 'module'),
            sort_order=data.get('sort_order', 0),
            created_by_id=current_user_id
        )

        session.add(module)
        session.commit()

        return jsonify(module.to_dict()), 201
    finally:
        session.close()


@modules_bp.route('/<int:module_id>', methods=['PUT'])
@jwt_required()
def update_module(module_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        module = session.query(Module).get(module_id)
        if not module:
            return jsonify({'error': '模块不存在'}), 404

        if not check_project_permission(session, current_user_id, module.project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        if 'name' in data:
            module.name = data['name']
        if 'parent_id' in data:
            module.parent_id = data['parent_id']
        if 'sort_order' in data:
            module.sort_order = data['sort_order']

        session.commit()
        return jsonify(module.to_dict()), 200
    finally:
        session.close()


@modules_bp.route('/<int:module_id>', methods=['DELETE'])
@jwt_required()
def delete_module(module_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        module = session.query(Module).get(module_id)
        if not module:
            return jsonify({'error': '模块不存在'}), 404

        if not check_project_permission(session, current_user_id, module.project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        children = session.query(Module).filter_by(parent_id=module_id).all()
        for child in children:
            child.parent_id = None

        session.delete(module)
        session.commit()

        return jsonify({'message': '删除成功'}), 200
    finally:
        session.close()
