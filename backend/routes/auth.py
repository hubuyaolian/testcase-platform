from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from database import Session
from models import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    session = Session()

    try:
        if not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'error': '用户名、邮箱和密码不能为空'}), 400

        if session.query(User).filter_by(username=data['username']).first():
            return jsonify({'error': '用户名已存在'}), 400

        if session.query(User).filter_by(email=data['email']).first():
            return jsonify({'error': '邮箱已存在'}), 400

        user = User(
            username=data['username'],
            email=data['email'],
            phone=data.get('phone')
        )
        user.set_password(data['password'])

        session.add(user)
        session.commit()

        return jsonify({
            'message': '注册成功',
            'user': user.to_dict()
        }), 201
    finally:
        session.close()


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    session = Session()

    try:
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return jsonify({'error': '用户名和密码不能为空'}), 400

        user = session.query(User).filter(
            (User.username == username) | (User.email == username)
        ).first()

        if not user or not user.check_password(password):
            return jsonify({'error': '用户名或密码错误'}), 401

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return jsonify({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
    finally:
        session.close()


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    current_user_id = get_jwt_identity()
    access_token = create_access_token(identity=current_user_id)
    return jsonify({'access_token': access_token}), 200


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    return jsonify({'message': '登出成功'}), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        user = session.query(User).get(current_user_id)
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        return jsonify(user.to_dict()), 200
    finally:
        session.close()


@auth_bp.route('/password', methods=['POST'])
@jwt_required()
def change_password():
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        user = session.query(User).get(current_user_id)
        data = request.get_json()

        old_password = data.get('old_password')
        new_password = data.get('new_password')

        if not old_password or not new_password:
            return jsonify({'error': '请提供旧密码和新密码'}), 400

        if not user.check_password(old_password):
            return jsonify({'error': '旧密码错误'}), 400

        user.set_password(new_password)
        session.commit()

        return jsonify({'message': '密码修改成功'}), 200
    finally:
        session.close()
