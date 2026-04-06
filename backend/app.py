import os
from datetime import timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from database import engine, Session, Base

SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=2)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=7)

CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})
jwt = JWTManager(app)

# 导入模型（在 db 之后）
from models import User, Project, ProjectMember, Module, TestSuite, TestCase, TestExecution, SuiteExecution, TestReport

# 创建表
Base.metadata.create_all(bind=engine)


@app.teardown_request
def teardown_request(exception=None):
    Session.remove()


@app.route('/api/v1/health')
def health():
    return {'status': 'ok'}


from routes.auth import auth_bp
from routes.projects import projects_bp
from routes.modules import modules_bp
from routes.cases import cases_bp
from routes.suites import suites_bp
from routes.executions import executions_bp
from routes.reports import reports_bp
from routes.import_export import ie_bp

app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
app.register_blueprint(projects_bp, url_prefix='/api/v1/projects')
app.register_blueprint(modules_bp, url_prefix='/api/v1/modules')
app.register_blueprint(cases_bp, url_prefix='/api/v1/cases')
app.register_blueprint(suites_bp, url_prefix='/api/v1/suites')
app.register_blueprint(executions_bp, url_prefix='/api/v1/executions')
app.register_blueprint(reports_bp, url_prefix='/api/v1/reports')
app.register_blueprint(ie_bp, url_prefix='/api/v1')

if __name__ == '__main__':
    app.run(debug=False, port=5001, use_reloader=False)
