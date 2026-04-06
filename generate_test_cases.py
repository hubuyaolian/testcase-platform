#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试用例导出工具
支持导出为：Excel、YAML、XMind、Markdown 四种格式
"""

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
import yaml
import json
import zipfile
import os
from datetime import datetime

# 测试用例数据
TEST_CASES = [
    # 用户认证模块
    {"id": "TC_Auth_001", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-正常注册", "priority": "P0", "precondition": "无", "steps": "1. 访问注册页面\n2. 输入用户名'testuser001'\n3. 输入邮箱'test001@example.com'\n4. 输入密码'Test1234'\n5. 点击注册", "test_data": "用户名：testuser001\n邮箱：test001@example.com\n密码：Test1234", "expected": "注册成功，自动跳转登录页，提示'注册成功'", "method": "场景法", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_002", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-用户名4字符-边界", "priority": "P0", "precondition": "无", "steps": "1. 输入4字符用户名\n2. 输入其他必填信息\n3. 点击注册", "test_data": "用户名：user", "expected": "注册成功", "method": "边界值分析", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_003", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-用户名3字符-无效", "priority": "P1", "precondition": "无", "steps": "1. 输入3字符用户名\n2. 输入其他必填信息\n3. 点击注册", "test_data": "用户名：usr", "expected": "输入框下方显示'用户名需4-32字符'", "method": "边界值分析", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_004", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-用户名32字符-边界", "priority": "P0", "precondition": "无", "steps": "1. 输入32字符用户名\n2. 输入其他必填信息\n3. 点击注册", "test_data": "用户名：abcdefghijklmnopqrstuvwxyz123456", "expected": "注册成功", "method": "边界值分析", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_005", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-用户名33字符-无效", "priority": "P1", "precondition": "无", "steps": "1. 输入33字符用户名\n2. 输入其他必填信息\n3. 点击注册", "test_data": "用户名：abcdefghijklmnopqrstuvwxyz1234567", "expected": "输入框下方显示'用户名需4-32字符'", "method": "边界值分析", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_006", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-用户名重复", "priority": "P1", "precondition": "用户已存在", "steps": "1. 输入已存在的用户名\n2. 输入其他必填信息\n3. 点击注册", "test_data": "用户名：admin", "expected": "提示'用户名已存在'", "method": "场景法", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_007", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-邮箱格式正确", "priority": "P0", "precondition": "无", "steps": "1. 输入正确格式邮箱\n2. 输入其他必填信息\n3. 点击注册", "test_data": "邮箱：test@example.com", "expected": "邮箱校验通过", "method": "等价类划分", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_008", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-邮箱无@符号", "priority": "P1", "precondition": "无", "steps": "1. 输入无@的邮箱\n2. 输入其他必填信息\n3. 点击注册", "test_data": "邮箱：testexample.com", "expected": "输入框下方显示'邮箱格式不正确'", "method": "等价类划分", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_009", "module": "用户认证", "sub_module": "用户注册", "title": "用户注册-邮箱无域名", "priority": "P1", "precondition": "无", "steps": "1. 输入无域名的邮箱\n2. 输入其他必填信息\n3. 点击注册", "test_data": "邮箱：test@", "expected": "输入框下方显示'邮箱格式不正确'", "method": "等价类划分", "requirement": "R-Auth-001"},
    {"id": "TC_Auth_010", "module": "用户认证", "sub_module": "用户登录", "title": "用户登录-用户名密码正确", "priority": "P0", "precondition": "用户已注册", "steps": "1. 输入正确的用户名\n2. 输入正确的密码\n3. 点击登录", "test_data": "用户名：testuser001\n密码：Test1234", "expected": "登录成功，跳转首页，显示Access Token和Refresh Token", "method": "场景法", "requirement": "R-Auth-002"},
    {"id": "TC_Auth_011", "module": "用户认证", "sub_module": "用户登录", "title": "用户登录-邮箱登录", "priority": "P0", "precondition": "用户已注册", "steps": "1. 输入注册的邮箱\n2. 输入正确的密码\n3. 点击登录", "test_data": "邮箱：test001@example.com\n密码：Test1234", "expected": "登录成功，跳转首页", "method": "场景法", "requirement": "R-Auth-002"},
    {"id": "TC_Auth_012", "module": "用户认证", "sub_module": "用户登录", "title": "用户登录-用户名错误", "priority": "P1", "precondition": "无", "steps": "1. 输入不存在的用户名\n2. 输入任意密码\n3. 点击登录", "test_data": "用户名：nonexist\n密码：Test1234", "expected": "提示'用户名或密码错误'", "method": "场景法", "requirement": "R-Auth-002"},
    {"id": "TC_Auth_013", "module": "用户认证", "sub_module": "Token管理", "title": "Token刷新-Access Token有效", "priority": "P0", "precondition": "已登录，获取Refresh Token", "steps": "1. 调用刷新接口\n2. 携带有效Refresh Token", "test_data": "Refresh Token：xxx", "expected": "返回新的Access Token", "method": "场景法", "requirement": "R-Auth-003"},
    {"id": "TC_Auth_014", "module": "用户认证", "sub_module": "Token管理", "title": "Token刷新-Refresh Token过期", "priority": "P1", "precondition": "Refresh Token已过期", "steps": "1. 等待Refresh Token过期（约7天）\n2. 调用刷新接口", "test_data": "Refresh Token：过期token", "expected": "返回401，需重新登录", "method": "边界值分析", "requirement": "R-Auth-003"},
    {"id": "TC_Auth_015", "module": "用户认证", "sub_module": "密码管理", "title": "修改密码-原密码正确", "priority": "P0", "precondition": "已登录", "steps": "1. 进入修改密码页面\n2. 输入原密码\n3. 输入新密码\n4. 确认新密码\n5. 点击保存", "test_data": "原密码：Test1234\n新密码：NewPass99", "expected": "修改成功，提示'密码修改成功'", "method": "场景法", "requirement": "R-Auth-004"},
    {"id": "TC_Auth_016", "module": "用户认证", "sub_module": "密码管理", "title": "修改密码-原密码错误", "priority": "P1", "precondition": "已登录", "steps": "1. 输入错误的原密码\n2. 输入新密码\n3. 确认新密码\n4. 点击保存", "test_data": "原密码：WrongPass1\n新密码：NewPass99", "expected": "提示'原密码错误'", "method": "场景法", "requirement": "R-Auth-004"},

    # 项目管理模块
    {"id": "TC_Project_001", "module": "项目管理", "sub_module": "项目创建", "title": "创建项目-正常创建", "priority": "P0", "precondition": "管理员或组长登录", "steps": "1. 进入创建项目页面\n2. 输入项目名称'测试项目A'\n3. 输入项目Key'TEST'\n4. 输入描述'用于测试'\n5. 点击创建", "test_data": "项目名称：测试项目A\n项目Key：TEST\n描述：用于测试", "expected": "创建成功，页面跳转至项目详情，显示项目信息", "method": "场景法", "requirement": "R-Project-001"},
    {"id": "TC_Project_002", "module": "项目管理", "sub_module": "项目创建", "title": "创建项目-项目Key唯一性", "priority": "P0", "precondition": "项目Key已存在", "steps": "1. 输入已存在的项目Key\n2. 填写其他信息\n3. 点击创建", "test_data": "项目Key：TEST（已存在）", "expected": "提示'项目Key已存在'", "method": "场景法", "requirement": "R-Project-001"},
    {"id": "TC_Project_003", "module": "项目管理", "sub_module": "项目创建", "title": "创建项目-项目Key 2字符-边界", "priority": "P0", "precondition": "管理员登录", "steps": "1. 输入2字符的项目Key\n2. 填写其他信息\n3. 点击创建", "test_data": "项目Key：TP", "expected": "创建成功", "method": "边界值分析", "requirement": "R-Project-001"},
    {"id": "TC_Project_004", "module": "项目管理", "sub_module": "项目创建", "title": "创建项目-项目Key 1字符-无效", "priority": "P1", "precondition": "管理员登录", "steps": "1. 输入1字符的项目Key\n2. 填写其他信息\n3. 点击创建", "test_data": "项目Key：T", "expected": "提示'项目Key需2-10字符'", "method": "边界值分析", "requirement": "R-Project-001"},
    {"id": "TC_Project_005", "module": "项目管理", "sub_module": "项目创建", "title": "创建项目-项目Key 10字符-边界", "priority": "P0", "precondition": "管理员登录", "steps": "1. 输入10字符的项目Key\n2. 填写其他信息\n3. 点击创建", "test_data": "项目Key：TESTPROJEC", "expected": "创建成功", "method": "边界值分析", "requirement": "R-Project-001"},
    {"id": "TC_Project_006", "module": "项目管理", "sub_module": "项目创建", "title": "创建项目-项目Key 11字符-无效", "priority": "P1", "precondition": "管理员登录", "steps": "1. 输入11字符的项目Key\n2. 填写其他信息\n3. 点击创建", "test_data": "项目Key：TESTPROJECTS", "expected": "提示'项目Key需2-10字符'", "method": "边界值分析", "requirement": "R-Project-001"},
    {"id": "TC_Project_007", "module": "项目管理", "sub_module": "项目创建", "title": "创建项目-项目Key包含数字", "priority": "P1", "precondition": "管理员登录", "steps": "1. 输入包含数字的项目Key\n2. 填写其他信息\n3. 点击创建", "test_data": "项目Key：TEST123", "expected": "提示'项目Key只能包含字母'", "method": "等价类划分", "requirement": "R-Project-001"},
    {"id": "TC_Project_008", "module": "项目管理", "sub_module": "项目成员", "title": "邀请成员-通过用户名", "priority": "P0", "precondition": "管理员登录，项目已存在", "steps": "1. 进入项目成员页面\n2. 点击邀请成员\n3. 输入用户名'testuser'\n4. 选择角色editor\n5. 点击邀请", "test_data": "用户名：testuser\n角色：editor", "expected": "邀请成功，成员添加到列表", "method": "场景法", "requirement": "R-Project-004"},
    {"id": "TC_Project_009", "module": "项目管理", "sub_module": "项目成员", "title": "邀请成员-用户不存在", "priority": "P1", "precondition": "管理员登录", "steps": "1. 输入不存在的用户名\n2. 选择角色\n3. 点击邀请", "test_data": "用户名：nonexistuser", "expected": "提示'用户不存在'", "method": "场景法", "requirement": "R-Project-004"},
    {"id": "TC_Project_010", "module": "项目管理", "sub_module": "项目成员", "title": "修改成员角色-admin改为viewer", "priority": "P0", "precondition": "管理员登录，有多个成员", "steps": "1. 进入项目成员列表\n2. 找到admin角色的成员\n3. 修改角色为viewer\n4. 确认修改", "test_data": "原角色：admin\n新角色：viewer", "expected": "修改成功，成员角色更新为viewer", "method": "场景法", "requirement": "R-Project-005"},
    {"id": "TC_Project_011", "module": "项目管理", "sub_module": "项目状态", "title": "归档项目", "priority": "P0", "precondition": "管理员登录，项目active状态", "steps": "1. 进入项目设置\n2. 点击归档项目\n3. 确认归档", "test_data": "-", "expected": "项目状态变为archived，移出活跃项目列表", "method": "场景法", "requirement": "R-Project-003"},
    {"id": "TC_Project_012", "module": "项目管理", "sub_module": "项目状态", "title": "删除项目-软删除", "priority": "P0", "precondition": "管理员登录", "steps": "1. 进入项目设置\n2. 点击删除项目\n3. 确认删除", "test_data": "-", "expected": "项目软删除成功，可在回收站恢复", "method": "场景法", "requirement": "R-Project-004"},

    # 测试用例模块
    {"id": "TC_Case_001", "module": "测试用例", "sub_module": "用例创建", "title": "创建用例-完整信息", "priority": "P0", "precondition": "已创建项目，editor角色", "steps": "1. 进入项目用例页面\n2. 点击创建用例\n3. 选择模块\n4. 填写标题'登录功能测试'\n5. 选择优先级P0\n6. 填写前置条件\n7. 添加测试步骤\n8. 添加测试数据\n9. 添加标签\n10. 点击保存", "test_data": "标题：登录功能测试\n优先级：P0\n前置条件：用户已打开登录页面", "expected": "用例创建成功，自动生成用例编号如TEST-20260328-001", "method": "场景法", "requirement": "R-Case-001"},
    {"id": "TC_Case_002", "module": "测试用例", "sub_module": "用例创建", "title": "创建用例-必填字段-仅标题", "priority": "P0", "precondition": "已创建项目，editor角色", "steps": "1. 仅填写标题\n2. 点击保存", "test_data": "标题：仅标题用例\n优先级：P1（默认）", "expected": "用例创建成功，其他字段为空或默认值", "method": "等价类划分", "requirement": "R-Case-001"},
    {"id": "TC_Case_003", "module": "测试用例", "sub_module": "用例创建", "title": "创建用例-标题500字符-边界", "priority": "P0", "precondition": "editor角色", "steps": "1. 输入500字符的标题\n2. 点击保存", "test_data": "标题：500字符字符串", "expected": "创建成功", "method": "边界值分析", "requirement": "R-Case-001"},
    {"id": "TC_Case_004", "module": "测试用例", "sub_module": "用例创建", "title": "创建用例-标题501字符-无效", "priority": "P1", "precondition": "editor角色", "steps": "1. 输入501字符的标题\n2. 点击保存", "test_data": "标题：501字符字符串", "expected": "提示'标题最多500字符'", "method": "边界值分析", "requirement": "R-Case-001"},
    {"id": "TC_Case_005", "module": "测试用例", "sub_module": "用例创建", "title": "创建用例-用例编号自动生成", "priority": "P0", "precondition": "已创建项目", "steps": "1. 创建用例\n2. 保存后查看", "test_data": "项目Key：TEST\n日期：20260328", "expected": "用例编号格式：TEST-20260328-XXX", "method": "场景法", "requirement": "R-Case-003"},
    {"id": "TC_Case_006", "module": "测试用例", "sub_module": "用例状态", "title": "用例状态流转-draft→review", "priority": "P0", "precondition": "用例draft状态", "steps": "1. 打开用例\n2. 提交审核", "test_data": "-", "expected": "状态变更为review", "method": "状态迁移", "requirement": "R-Case-002"},
    {"id": "TC_Case_007", "module": "测试用例", "sub_module": "用例状态", "title": "用例状态流转-review→approved", "priority": "P0", "precondition": "用例review状态", "steps": "1. 打开用例\n2. 审核通过", "test_data": "-", "expected": "状态变更为approved", "method": "状态迁移", "requirement": "R-Case-002"},
    {"id": "TC_Case_008", "module": "测试用例", "sub_module": "用例状态", "title": "用例状态流转-approved→published", "priority": "P0", "precondition": "用例approved状态", "steps": "1. 打开用例\n2. 发布用例", "test_data": "-", "expected": "状态变更为published，可执行", "method": "状态迁移", "requirement": "R-Case-002"},
    {"id": "TC_Case_009", "module": "测试用例", "sub_module": "用例复制", "title": "复制用例-同项目同模块", "priority": "P0", "precondition": "用例已存在", "steps": "1. 打开用例详情\n2. 点击复制\n3. 选择同项目同模块\n4. 确认复制", "test_data": "-", "expected": "生成新用例，编号递增，内容一致", "method": "场景法", "requirement": "R-Case-003"},
    {"id": "TC_Case_010", "module": "测试用例", "sub_module": "批量操作", "title": "批量选择用例", "priority": "P0", "precondition": "用例列表≥5条", "steps": "1. 进入用例列表\n2. 勾选5个用例", "test_data": "-", "expected": "5个用例被选中，显示选中数量", "method": "场景法", "requirement": "R-Case-004"},
    {"id": "TC_Case_011", "module": "测试用例", "sub_module": "批量操作", "title": "批量删除用例", "priority": "P0", "precondition": "已有多个用例", "steps": "1. 勾选3个用例\n2. 点击批量删除\n3. 确认删除", "test_data": "-", "expected": "3个用例被删除，进入回收站", "method": "场景法", "requirement": "R-Case-004"},
    {"id": "TC_Case_012", "module": "测试用例", "sub_module": "筛选排序", "title": "筛选-按优先级", "priority": "P0", "precondition": "有各优先级用例", "steps": "1. 筛选优先级P0\n2. 查看用例列表", "test_data": "-", "expected": "仅显示P0优先级的用例", "method": "场景法", "requirement": "R-Case-006"},

    # 测试任务模块
    {"id": "TC_Task_001", "module": "测试任务", "sub_module": "任务创建", "title": "创建设计任务-完整信息", "priority": "P0", "precondition": "项目已创建", "steps": "1. 进入任务页面\n2. 点击创建任务\n3. 选择'用例设计任务'\n4. 填写任务名称\n5. 填写任务描述\n6. 选择项目\n7. 设置截止日期\n8. 点击创建", "test_data": "任务名称：第一轮用例设计\n类型：design\n截止日期：2026-04-01", "expected": "任务创建成功，状态为pending", "method": "场景法", "requirement": "R-Task-001"},
    {"id": "TC_Task_002", "module": "测试任务", "sub_module": "任务创建", "title": "创建执行任务-关联设计任务", "priority": "P0", "precondition": "已有已完成的设计任务", "steps": "1. 创建执行任务\n2. 选择'用例执行任务'\n3. 关联已完成的设计任务\n4. 创建", "test_data": "关联设计任务：已完成的设计任务A", "expected": "任务创建成功，自动同步设计任务的用例", "method": "场景法", "requirement": "R-Task-002"},
    {"id": "TC_Task_003", "module": "测试任务", "sub_module": "任务状态", "title": "任务状态-pending→in_progress", "priority": "P0", "precondition": "任务状态为pending", "steps": "1. 打开任务详情\n2. 点击开始任务", "test_data": "-", "expected": "状态变更为in_progress", "method": "状态迁移", "requirement": "R-Task-004"},
    {"id": "TC_Task_004", "module": "测试任务", "sub_module": "任务状态", "title": "任务状态-in_progress→completed", "priority": "P0", "precondition": "任务状态为in_progress", "steps": "1. 打开任务详情\n2. 完成所有用例设计/执行\n3. 点击完成任务", "test_data": "-", "expected": "状态变更为completed", "method": "状态迁移", "requirement": "R-Task-004"},
    {"id": "TC_Task_005", "module": "测试任务", "sub_module": "用例同步", "title": "用例同步-新增用例自动同步", "priority": "P0", "precondition": "关联设计任务的执行任务", "steps": "1. 在设计任务中新增用例\n2. 查看执行任务详情", "test_data": "-", "expected": "执行任务自动显示新增的用例", "method": "场景法", "requirement": "R-Task-005"},

    # 导入导出模块
    {"id": "TC_Import_001", "module": "导入导出", "sub_module": "Excel导入", "title": "Excel导入-正常导入", "priority": "P0", "precondition": "已准备符合格式的Excel文件", "steps": "1. 点击导入\n2. 选择Excel文件\n3. 上传", "test_data": "Excel文件：10条用例", "expected": "导入成功，提示'成功导入10条用例'", "method": "场景法", "requirement": "R-Import-001"},
    {"id": "TC_Import_002", "module": "导入导出", "sub_module": "Excel导入", "title": "Excel导入-文件大小10MB", "priority": "P0", "precondition": "文件大小正好10MB", "steps": "1. 上传10MB的Excel文件", "test_data": "文件大小：10MB", "expected": "上传成功", "method": "边界值分析", "requirement": "R-Import-001"},
    {"id": "TC_Import_003", "module": "导入导出", "sub_module": "Excel导入", "title": "Excel导入-文件大小超10MB", "priority": "P1", "precondition": "文件大小超过10MB", "steps": "1. 上传11MB的Excel文件", "test_data": "文件大小：11MB", "expected": "提示'文件大小不能超过10MB'", "method": "边界值分析", "requirement": "R-Import-001"},
    {"id": "TC_Import_004", "module": "导入导出", "sub_module": "Excel导出", "title": "Excel导出-按项目导出全部", "priority": "P0", "precondition": "项目有多个用例", "steps": "1. 进入项目\n2. 点击导出\n3. 选择Excel格式\n4. 选择导出全部", "test_data": "-", "expected": "下载包含所有用例的Excel文件", "method": "场景法", "requirement": "R-Export-001"},
    {"id": "TC_Import_005", "module": "导入导出", "sub_module": "YAML导入", "title": "YAML导入-正常导入", "priority": "P0", "precondition": "有符合格式的YAML文件", "steps": "1. 选择YAML文件\n2. 上传导入", "test_data": "YAML内容：结构化用例数据", "expected": "导入成功", "method": "场景法", "requirement": "R-Import-001"},
    {"id": "TC_Import_006", "module": "导入导出", "sub_module": "XMind导入", "title": "XMind导入-正常导入", "priority": "P0", "precondition": "有XMind文件", "steps": "1. 选择XMind文件\n2. 上传导入", "test_data": "XMind内容：中心主题-分支-用例", "expected": "中心主题作为模块，分支作为子模块或用例", "method": "场景法", "requirement": "R-Import-003"},

    # 测试执行模块
    {"id": "TC_Exec_001", "module": "测试执行", "sub_module": "单用例执行", "title": "单用例执行-通过", "priority": "P0", "precondition": "用例已发布", "steps": "1. 选择用例\n2. 选择环境test\n3. 点击执行\n4. 填写执行结果passed\n5. 填写实际结果\n6. 保存", "test_data": "环境：test\n执行结果：passed", "expected": "执行记录保存成功，状态显示passed", "method": "场景法", "requirement": "R-Exec-001"},
    {"id": "TC_Exec_002", "module": "测试执行", "sub_module": "单用例执行", "title": "单用例执行-失败", "priority": "P0", "precondition": "用例已发布", "steps": "1. 执行用例\n2. 填写执行结果failed\n3. 填写失败原因\n4. 保存", "test_data": "失败原因：页面元素定位不到", "expected": "执行记录保存，状态failed，关联缺陷", "method": "场景法", "requirement": "R-Exec-001"},
    {"id": "TC_Exec_003", "module": "测试执行", "sub_module": "批量执行", "title": "批量执行-选择多个用例", "priority": "P0", "precondition": "用例列表≥10条", "steps": "1. 勾选10个用例\n2. 点击批量执行\n3. 选择环境\n4. 开始执行", "test_data": "选择的用例：10个", "expected": "进入批量执行页面", "method": "场景法", "requirement": "R-Exec-002"},
    {"id": "TC_Exec_004", "module": "测试执行", "sub_module": "套件执行", "title": "套件执行-执行全部用例", "priority": "P0", "precondition": "套件有10个用例", "steps": "1. 进入套件\n2. 点击执行套件\n3. 选择环境\n4. 开始执行", "test_data": "套件包含10个用例", "expected": "开始批量执行，显示进度", "method": "场景法", "requirement": "R-Exec-003"},

    # 测试报告模块
    {"id": "TC_Report_001", "module": "测试报告", "sub_module": "报告生成", "title": "执行报告-自动生成", "priority": "P0", "precondition": "套件执行完成", "steps": "1. 完成套件执行\n2. 查看报告", "test_data": "-", "expected": "自动生成执行报告", "method": "场景法", "requirement": "R-Report-001"},
    {"id": "TC_Report_002", "module": "测试报告", "sub_module": "报告生成", "title": "汇总报告-手动生成", "priority": "P0", "precondition": "有执行记录", "steps": "1. 点击生成汇总报告\n2. 选择时间范围\n3. 生成", "test_data": "时间范围：最近7天", "expected": "生成包含项目整体进度的报告", "method": "场景法", "requirement": "R-Report-002"},

    # 权限安全模块
    {"id": "TC_Sec_001", "module": "权限安全", "sub_module": "权限管理", "title": "权限-admin创建项目", "priority": "P0", "precondition": "admin角色", "steps": "1. admin登录\n2. 创建项目", "test_data": "-", "expected": "创建成功", "method": "判定表", "requirement": "R-Permission"},
    {"id": "TC_Sec_002", "module": "权限安全", "sub_module": "权限管理", "title": "权限-member创建项目", "priority": "P1", "precondition": "member角色", "steps": "1. member登录\n2. 创建项目", "test_data": "-", "expected": "提示权限不足", "method": "判定表", "requirement": "R-Permission"},
    {"id": "TC_Sec_003", "module": "权限安全", "sub_module": "权限管理", "title": "权限-viewer创建用例", "priority": "P1", "precondition": "viewer角色", "steps": "1. viewer登录\n2. 创建用例", "test_data": "-", "expected": "创建按钮不可见或提示权限不足", "method": "判定表", "requirement": "R-Permission"},
    {"id": "TC_Sec_004", "module": "权限安全", "sub_module": "API安全", "title": "API访问-无Token", "priority": "P1", "precondition": "无登录", "steps": "1. 直接访问API", "test_data": "-", "expected": "返回401未授权", "method": "场景法", "requirement": "R-Security"},
    {"id": "TC_Sec_005", "module": "权限安全", "sub_module": "API安全", "title": "API访问-SQL注入防护", "priority": "P1", "precondition": "已登录", "steps": "1. 在查询参数中输入SQL注入payload\n2. 发送请求", "test_data": "payload：' OR '1'='1", "expected": "SQL注入被拦截，返回错误", "method": "等价类划分", "requirement": "R-Security"},
]


def export_to_excel(cases, filename):
    """导出为Excel格式"""
    wb = Workbook()
    ws = wb.active
    ws.title = "测试用例"

    # 定义样式
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # 写入表头
    headers = ["用例ID", "模块", "子模块", "用例标题", "优先级", "前置条件", "测试步骤", "测试数据", "预期结果", "设计方法", "关联需求"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # 写入数据
    for row, case in enumerate(cases, 2):
        ws.cell(row=row, column=1, value=case["id"]).border = thin_border
        ws.cell(row=row, column=2, value=case["module"]).border = thin_border
        ws.cell(row=row, column=3, value=case["sub_module"]).border = thin_border
        ws.cell(row=row, column=4, value=case["title"]).border = thin_border
        ws.cell(row=row, column=5, value=case["priority"]).border = thin_border
        ws.cell(row=row, column=6, value=case["precondition"]).border = thin_border
        ws.cell(row=row, column=7, value=case["steps"]).border = thin_border
        ws.cell(row=row, column=8, value=case["test_data"]).border = thin_border
        ws.cell(row=row, column=9, value=case["expected"]).border = thin_border
        ws.cell(row=row, column=10, value=case["method"]).border = thin_border
        ws.cell(row=row, column=11, value=case["requirement"]).border = thin_border

    # 设置列宽
    column_widths = [15, 12, 12, 25, 8, 15, 40, 25, 35, 12, 15]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # 设置行高
    ws.row_dimensions[1].height = 30
    for row in range(2, len(cases) + 2):
        ws.row_dimensions[row].height = 60

    wb.save(filename)
    print(f"Excel文件已生成: {filename}")


def export_to_yaml(cases, filename):
    """导出为YAML格式"""
    yaml_data = {
        "project": "TestCase Platform",
        "version": "V1.1",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_cases": len(cases),
        "test_cases": []
    }

    for case in cases:
        yaml_data["test_cases"].append({
            "id": case["id"],
            "module": case["module"],
            "sub_module": case["sub_module"],
            "title": case["title"],
            "priority": case["priority"],
            "precondition": case["precondition"],
            "steps": case["steps"].split("\n"),
            "test_data": case["test_data"],
            "expected": case["expected"],
            "method": case["method"],
            "requirement": case["requirement"]
        })

    with open(filename, 'w', encoding='utf-8') as f:
        yaml.dump(yaml_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"YAML文件已生成: {filename}")


def export_to_xmind(cases, filename):
    """导出为XMind格式（ZIP压缩包，包含JSON结构）"""

    # 构建XMind 8的JSON结构
    xmind_content = {
        "id": "testcases",
        "title": "测试用例管理平台",
        "rootTopic": {
            "id": "root",
            "title": "测试用例管理平台",
            "children": {
                "attached": []
            }
        }
    }

    # 按模块分组
    modules = {}
    for case in cases:
        module = case["module"]
        if module not in modules:
            modules[module] = {
                "id": f"module_{module}",
                "title": module,
                "children": {"attached": []}
            }
        modules[module]["children"]["attached"].append({
            "id": case["id"],
            "title": f"[{case['priority']}] {case['title']}",
            "children": {"attached": [
                {"id": f"{case['id']}_pre", "title": f"前置条件: {case['precondition']}"},
                {"id": f"{case['id']}_steps", "title": f"测试步骤:\n{case['steps']}"},
                {"id": f"{case['id']}_data", "title": f"测试数据: {case['test_data']}"},
                {"id": f"{case['id']}_expected", "title": f"预期结果: {case['expected']}"},
                {"id": f"{case['id']}_method", "title": f"设计方法: {case['method']}"}
            ]}
        })

    xmind_content["rootTopic"]["children"]["attached"] = list(modules.values())

    # 创建XMind文件（ZIP格式）
    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as zf:
        # 添加content.json
        zf.writestr('content.json', json.dumps(xmind_content, ensure_ascii=False, indent=2))

        # 添加manifest.xml
        manifest = '''<?xml version="1.0" encoding="UTF-8"?>
<manifest>
    <file path="content.json" media-type="application/json"/>
</manifest>'''
        zf.writestr('manifest.xml', manifest)

    print(f"XMind文件已生成: {filename}")


def export_to_markdown(cases, filename):
    """导出为Markdown格式（简化版大纲）"""

    # 按模块分组
    modules = {}
    for case in cases:
        module = case["module"]
        if module not in modules:
            modules[module] = []
        modules[module].append(case)

    content = []
    content.append("# 测试用例管理平台\n")
    content.append(f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    content.append(f"> 总用例数: {len(cases)}\n\n")
    content.append("---\n\n")

    for module, module_cases in modules.items():
        content.append(f"## {module}\n\n")

        sub_modules = {}
        for case in module_cases:
            sub = case["sub_module"]
            if sub not in sub_modules:
                sub_modules[sub] = []
            sub_modules[sub].append(case)

        for sub_module, sub_cases in sub_modules.items():
            content.append(f"### {sub_module}\n\n")
            for case in sub_cases:
                content.append(f"#### {case['title']}\n\n")
                content.append(f"- **用例ID**: {case['id']}\n")
                content.append(f"- **优先级**: {case['priority']}\n")
                content.append(f"- **前置条件**: {case['precondition']}\n")
                content.append(f"- **测试步骤**: \n")
                for step in case['steps'].split('\n'):
                    content.append(f"  {step}\n")
                content.append(f"- **测试数据**: {case['test_data']}\n")
                content.append(f"- **预期结果**: {case['expected']}\n")
                content.append(f"- **设计方法**: {case['method']}\n")
                content.append(f"- **关联需求**: {case['requirement']}\n")
                content.append("\n")

    with open(filename, 'w', encoding='utf-8') as f:
        f.writelines(content)

    print(f"Markdown文件已生成: {filename}")


def main():
    """主函数"""
    output_dir = "/Users/huangyang/code/tests"

    # 生成四种格式的文件
    export_to_excel(TEST_CASES, f"{output_dir}/test_cases.xlsx")
    export_to_yaml(TEST_CASES, f"{output_dir}/test_cases.yaml")
    export_to_xmind(TEST_CASES, f"{output_dir}/test_cases.xmind")
    export_to_markdown(TEST_CASES, f"{output_dir}/test_cases_outline.md")

    print("\n所有文件生成完成！")


if __name__ == "__main__":
    main()
