import io
from datetime import datetime
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from database import Session
from models import TestCase, Project, ProjectMember, Module

ie_bp = Blueprint('import_export', __name__)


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


@ie_bp.route('/cases/export', methods=['POST'])
@jwt_required()
def export_cases():
    """导出用例为 Excel"""
    current_user_id = get_jwt_identity()
    data = request.get_json() or {}
    session = Session()

    try:
        project_id = data.get('project_id')
        case_ids = data.get('case_ids', [])

        if not project_id:
            return jsonify({'error': '缺少 project_id'}), 400

        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        # 获取项目
        project = session.query(Project).get(project_id)
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        # 获取用例
        if case_ids:
            cases = session.query(TestCase).filter(
                TestCase.id.in_(case_ids),
                TestCase.project_id == project_id,
                TestCase.is_deleted == False
            ).all()
        else:
            cases = session.query(TestCase).filter_by(
                project_id=project_id,
                is_deleted=False
            ).all()

        # 创建工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "测试用例"

        # 设置表头样式
        header_fill = PatternFill(start_color="6366f1", end_color="6366f1", fill_type="solid")
        header_font = Font(bold=True, color="ffffff")
        header_alignment = Alignment(horizontal="center", vertical="center")

        # 表头
        headers = ['用例编号', '用例标题', '模块', '优先级', '状态', '前置条件', '测试步骤', '测试数据', '标签']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment

        # 获取模块映射
        modules = session.query(Module).filter_by(project_id=project_id).all()
        module_map = {m.id: m.name for m in modules}

        # 填充数据
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for row_idx, case in enumerate(cases, 2):
            # 用例编号
            ws.cell(row=row_idx, column=1, value=case.case_no)

            # 用例标题
            ws.cell(row=row_idx, column=2, value=case.title)

            # 模块
            ws.cell(row=row_idx, column=3, value=module_map.get(case.module_id, ''))

            # 优先级
            ws.cell(row=row_idx, column=4, value=case.priority)

            # 状态
            status_map = {'draft': '草稿', 'review': '审核中', 'approved': '已审核', 'published': '已发布'}
            ws.cell(row=row_idx, column=5, value=status_map.get(case.status, case.status))

            # 前置条件
            ws.cell(row=row_idx, column=6, value=case.preconditions or '')

            # 测试步骤
            if case.test_steps:
                steps_text = '\n'.join([f"{s.get('step', '')}. {s.get('action', '')} → {s.get('expected', '')}"
                                        for s in case.test_steps])
                ws.cell(row=row_idx, column=7, value=steps_text)

            # 测试数据
            if case.test_data:
                data_text = '\n'.join([f"{k}: {v}" for k, v in case.test_data.items()])
                ws.cell(row=row_idx, column=8, value=data_text)

            # 标签
            if case.tags:
                ws.cell(row=row_idx, column=9, value=', '.join(case.tags))

            # 设置边框
            for col in range(1, 10):
                ws.cell(row=row_idx, column=col).border = thin_border

        # 设置列宽
        column_widths = [18, 40, 15, 10, 12, 20, 40, 20, 15]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        # 保存到内存
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        filename = f"{project.key}_用例导出_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )

    finally:
        session.close()


@ie_bp.route('/cases/import', methods=['POST'])
@jwt_required()
def import_cases():
    """从 Excel 导入用例"""
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        if 'file' not in request.files:
            return jsonify({'error': '请上传文件'}), 400

        file = request.files['file']
        project_id = request.form.get('project_id', type=int)

        if not project_id:
            return jsonify({'error': '缺少 project_id'}), 400

        if not check_project_permission(session, current_user_id, project_id, ['admin', 'editor']):
            return jsonify({'error': '需要编辑权限'}), 403

        if file.filename == '':
            return jsonify({'error': '请选择文件'}), 400

        # 获取项目
        project = session.query(Project).get(project_id)
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        # 读取 Excel
        from openpyxl import load_workbook
        wb = load_workbook(file)
        ws = wb.active

        # 生成用例编号
        def generate_case_no():
            today = datetime.now().strftime('%Y%m%d')
            prefix = f"{project.key}-{today}-"

            last_case = session.query(TestCase).filter(
                TestCase.case_no.like(f"{prefix}%")
            ).order_by(TestCase.case_no.desc()).first()

            if last_case:
                last_seq = int(last_case.case_no.split('-')[-1])
                return f"{prefix}{last_seq + 1:03d}"
            return f"{prefix}001"

        # 导入结果
        imported = []
        errors = []
        row_num = 2

        for row in ws.iter_rows(min_row=2, values_only=True):
            row_num += 1
            if not row[1]:  # 跳过空行
                continue

            try:
                title = row[1]  # 用例标题
                if not title:
                    continue

                # 解析优先级
                priority_map = {'P0': 'P0', 'P1': 'P1', 'P2': 'P2', 'P3': 'P3', '0': 'P0', '1': 'P1', '2': 'P2', '3': 'P3'}
                priority = str(row[3] or 'P2').strip().upper()
                if priority in priority_map:
                    priority = priority_map[priority]
                elif priority.startswith('P'):
                    pass
                else:
                    priority = 'P2'

                # 解析状态
                status_map = {'草稿': 'draft', '审核中': 'review', '已审核': 'approved', '已发布': 'published'}
                status = str(row[4] or 'draft').strip()
                status = status_map.get(status, 'draft')

                # 解析模块
                module_name = row[2]
                module_id = None
                if module_name:
                    module = session.query(Module).filter_by(
                        project_id=project_id,
                        name=module_name
                    ).first()
                    if module:
                        module_id = module.id

                # 解析测试步骤
                test_steps = []
                if row[6]:
                    for line in str(row[6]).strip().split('\n'):
                        line = line.strip()
                        if line:
                            parts = line.split('→', 1)
                            action = parts[0].strip()
                            if len(parts) > 1:
                                action = action.split('.', 1)[-1].strip()
                                expected = parts[1].strip()
                            else:
                                expected = ''
                            if action:
                                test_steps.append({'action': action, 'expected': expected})

                # 解析测试数据
                test_data = {}
                if row[7]:
                    for line in str(row[7]).strip().split('\n'):
                        line = line.strip()
                        if ':' in line:
                            key, value = line.split(':', 1)
                            test_data[key.strip()] = value.strip()

                # 解析标签
                tags = []
                if row[8]:
                    tags = [t.strip() for t in str(row[8]).split(',') if t.strip()]

                # 创建用例
                case_no = generate_case_no()
                case = TestCase(
                    case_no=case_no,
                    title=title,
                    project_id=project_id,
                    module_id=module_id,
                    priority=priority,
                    status=status,
                    preconditions=row[5] or '',
                    test_steps=test_steps if test_steps else None,
                    test_data=test_data if test_data else None,
                    tags=tags if tags else None,
                    created_by_id=current_user_id
                )
                session.add(case)
                imported.append(case_no)

            except Exception as e:
                errors.append(f"第{row_num}行: {str(e)}")

        session.commit()

        return jsonify({
            'success': True,
            'imported_count': len(imported),
            'imported': imported[:100],  # 返回前100个
            'errors': errors[:50] if errors else []
        }), 200

    finally:
        session.close()


@ie_bp.route('/cases/template', methods=['GET'])
@jwt_required()
def download_template():
    """下载导入模板"""
    current_user_id = get_jwt_identity()
    session = Session()

    try:
        project_id = request.args.get('project_id', type=int)
        if not project_id:
            return jsonify({'error': '缺少 project_id'}), 400

        if not check_project_permission(session, current_user_id, project_id):
            return jsonify({'error': '无权限'}), 403

        project = session.query(Project).get(project_id)
        if not project:
            return jsonify({'error': '项目不存在'}), 404

        # 获取模块列表
        modules = session.query(Module).filter_by(project_id=project_id).all()

        # 创建工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "用例导入模板"

        # 表头
        header_fill = PatternFill(start_color="6366f1", end_color="6366f1", fill_type="solid")
        header_font = Font(bold=True, color="ffffff")
        header_alignment = Alignment(horizontal="center", vertical="center")

        headers = ['用例编号(自动)', '用例标题*', '模块', '优先级(P0/P1/P2/P3)', '状态(草稿/审核中/已审核/已发布)', '前置条件', '测试步骤(每行格式: 操作→预期结果)', '测试数据(每行格式: 键:值)', '标签(逗号分隔)']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment

        # 示例行
        example_data = [
            '自动生成', '登录功能测试', '', 'P1', '草稿',
            '用户已注册',
            '1. 输入用户名 → 显示用户名\n2. 输入密码 → 显示****\n3. 点击登录 → 跳转首页',
            'username: admin\npassword: 123456',
            '登录,核心功能'
        ]
        for col, value in enumerate(example_data, 1):
            ws.cell(row=2, column=col, value=value)

        # 设置列宽
        column_widths = [15, 30, 15, 15, 15, 20, 40, 20, 15]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        # 添加模块说明 sheet
        if modules:
            ws2 = wb.create_sheet("可用模块")
            ws2.cell(row=1, column=1, value="模块名称")
            for idx, m in enumerate(modules, 2):
                ws2.cell(row=idx, column=1, value=m.name)

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        filename = f"{project.key}_用例导入模板.xlsx"

        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )

    finally:
        session.close()
