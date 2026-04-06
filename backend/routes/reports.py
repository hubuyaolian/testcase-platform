from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import Session
from models import TestReport, ProjectMember, TestCase, TestExecution, SuiteExecution

reports_bp = Blueprint('reports', __name__)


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


@reports_bp.route('', methods=['GET'])
@jwt_required()
def list_reports():
    project_id = request.args.get('project_id', type=int)
    if not project_id:
        return jsonify({'error': '缺少 project_id'}), 400

    current_user_id = get_jwt_identity()
    session = Session()

    try:
        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        reports = session.query(TestReport).filter_by(project_id=project_id).order_by(TestReport.created_at.desc()).all()
        return jsonify([r.to_dict() for r in reports]), 200
    finally:
        session.close()


@reports_bp.route('', methods=['POST'])
@jwt_required()
def create_report():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    session = Session()

    try:
        project_id = data.get('project_id')
        report_type = data.get('type')

        if not project_id or not report_type:
            return jsonify({'error': '缺少 project_id 或 type'}), 400

        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        content = {}
        summary = {}

        if report_type == 'execution':
            suite_exec_id = data.get('suite_execution_id')
            suite_exec = session.query(SuiteExecution).get(suite_exec_id)

            if suite_exec:
                executions = session.query(TestExecution).filter_by(suite_execution_id=suite_exec_id).all()
                content = {
                    'suite_execution': suite_exec.to_dict(),
                    'executions': [e.to_dict() for e in executions],
                    'failed_cases': [e.to_dict() for e in executions if e.status == 'failed']
                }
                summary = {
                    'total': suite_exec.total_count,
                    'passed': suite_exec.passed_count,
                    'failed': suite_exec.failed_count,
                    'blocked': suite_exec.blocked_count,
                    'skipped': suite_exec.skipped_count,
                    'pass_rate': round(suite_exec.passed_count / suite_exec.total_count * 100, 2) if suite_exec.total_count > 0 else 0
                }

        elif report_type == 'summary':
            cases = session.query(TestCase).filter_by(project_id=project_id, is_deleted=False).all()
            executions = session.query(TestExecution).join(TestCase).filter(TestCase.project_id == project_id).all()

            status_counts = {'draft': 0, 'review': 0, 'approved': 0, 'published': 0}
            priority_counts = {'P0': 0, 'P1': 0, 'P2': 0, 'P3': 0}

            for case in cases:
                if case.status in status_counts:
                    status_counts[case.status] += 1
                if case.priority in priority_counts:
                    priority_counts[case.priority] += 1

            exec_status_counts = {'passed': 0, 'failed': 0, 'blocked': 0, 'skipped': 0, 'pending': 0, 'running': 0}
            for e in executions:
                if e.status in exec_status_counts:
                    exec_status_counts[e.status] += 1

            content = {
                'cases': [c.to_dict() for c in cases],
                'executions': [e.to_dict() for e in executions]
            }
            summary = {
                'total_cases': len(cases),
                'case_status_distribution': status_counts,
                'case_priority_distribution': priority_counts,
                'execution_status_distribution': exec_status_counts
            }

        elif report_type == 'trend':
            days = data.get('days', 30)
            start_date = datetime.utcnow() - timedelta(days=days)

            executions = session.query(TestExecution).join(TestCase).filter(
                TestCase.project_id == project_id,
                TestExecution.created_at >= start_date
            ).all()

            trend = {}
            for e in executions:
                date_key = e.created_at.strftime('%Y-%m-%d')
                if date_key not in trend:
                    trend[date_key] = {'total': 0, 'passed': 0, 'failed': 0}
                trend[date_key]['total'] += 1
                if e.status == 'passed':
                    trend[date_key]['passed'] += 1
                elif e.status == 'failed':
                    trend[date_key]['failed'] += 1

            content = {'trend': trend}
            summary = {
                'total_executions': len(executions),
                'period_days': days
            }

        report = TestReport(
            name=data.get('name', f"报告 - {datetime.now().strftime('%Y-%m-%d %H:%M')}"),
            type=report_type,
            project_id=project_id,
            suite_execution_id=data.get('suite_execution_id'),
            content=content,
            summary=summary,
            generated_by_id=current_user_id
        )

        session.add(report)
        session.commit()

        return jsonify(report.to_dict()), 201
    finally:
        session.close()


@reports_bp.route('/<int:report_id>', methods=['GET'])
@jwt_required()
def get_report(report_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        report = session.query(TestReport).get(report_id)
        if not report:
            return jsonify({'error': '报告不存在'}), 404

        if not check_project_permission(session, current_user_id, report.project_id):
            return jsonify({'error': '无权限'}), 403

        return jsonify(report.to_dict()), 200
    finally:
        session.close()


@reports_bp.route('/<int:report_id>', methods=['DELETE'])
@jwt_required()
def delete_report(report_id):
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        report = session.query(TestReport).get(report_id)
        if not report:
            return jsonify({'error': '报告不存在'}), 404

        if not check_project_permission(session, current_user_id, report.project_id, ['admin']):
            return jsonify({'error': '需要管理员权限'}), 403

        session.delete(report)
        session.commit()

        return jsonify({'message': '删除成功'}), 200
    finally:
        session.close()
