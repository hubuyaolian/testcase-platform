import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Play, CheckCircle2, XCircle, Clock, BarChart3 } from 'lucide-react';
import api from '../api';

export default function Executions() {
  const [executions, setExecutions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterStatus, setFilterStatus] = useState('');

  useEffect(() => {
    fetchExecutions();
  }, []);

  const fetchExecutions = async () => {
    try {
      const response = await api.get('/executions');
      setExecutions(response.data.executions || []);
    } catch (error) {
      console.error('获取执行记录失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredExecutions = executions.filter(e => {
    return !filterStatus || e.status === filterStatus;
  });

  const statusCounts = {
    total: executions.length,
    passed: executions.filter(e => e.status === 'passed').length,
    failed: executions.filter(e => e.status === 'failed').length,
    blocked: executions.filter(e => e.status === 'blocked').length,
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-slate-500">加载中...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* 标题区域 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">测试执行</h1>
          <p className="text-slate-500 mt-1">查看和管理测试执行记录</p>
        </div>
        <Link
          to="/cases"
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
        >
          <Play size={18} />
          <span className="font-medium">新建执行</span>
        </Link>
      </div>

      {/* 统计卡片 */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg p-4 shadow-sm border border-slate-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <BarChart3 size={20} className="text-blue-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{statusCounts.total}</p>
              <p className="text-sm text-slate-500">总执行数</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg p-4 shadow-sm border border-slate-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-green-100 rounded-lg">
              <CheckCircle2 size={20} className="text-green-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{statusCounts.passed}</p>
              <p className="text-sm text-slate-500">通过</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg p-4 shadow-sm border border-slate-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-red-100 rounded-lg">
              <XCircle size={20} className="text-red-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{statusCounts.failed}</p>
              <p className="text-sm text-slate-500">失败</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg p-4 shadow-sm border border-slate-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <Clock size={20} className="text-yellow-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{statusCounts.blocked}</p>
              <p className="text-sm text-slate-500">阻塞</p>
            </div>
          </div>
        </div>
      </div>

      {/* 筛选按钮 */}
      <div className="flex gap-2">
        {['', 'passed', 'failed', 'blocked'].map((status) => (
          <button
            key={status}
            onClick={() => setFilterStatus(status)}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filterStatus === status
                ? 'bg-blue-600 text-white'
                : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
            }`}
          >
            {status === '' ? '全部' : status === 'passed' ? '通过' : status === 'failed' ? '失败' : '阻塞'}
          </button>
        ))}
      </div>

      {/* 执行记录列表 */}
      {filteredExecutions.length > 0 ? (
        <div className="bg-white rounded-lg shadow-sm border border-slate-200 overflow-hidden">
          <div className="divide-y divide-slate-200">
            {filteredExecutions.map((execution) => (
              <div key={execution.id} className="p-4 flex items-center justify-between hover:bg-slate-50 transition-colors">
                <div className="flex items-center gap-4">
                  <div className={`p-2 rounded-lg ${
                    execution.status === 'passed' ? 'bg-green-100' : 
                    execution.status === 'failed' ? 'bg-red-100' : 'bg-yellow-100'
                  }`}>
                    {execution.status === 'passed' ? (
                      <CheckCircle2 size={20} className="text-green-600" />
                    ) : execution.status === 'failed' ? (
                      <XCircle size={20} className="text-red-600" />
                    ) : (
                      <Clock size={20} className="text-yellow-600" />
                    )}
                  </div>
                  <div>
                    <p className="font-medium text-slate-900">{execution.case_name || '未命名用例'}</p>
                    <p className="text-sm text-slate-500 mt-0.5">
                      {execution.case_no} · {execution.executed_by?.username || '未知'} · {new Date(execution.executed_at).toLocaleString('zh-CN')}
                    </p>
                  </div>
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  execution.status === 'passed' ? 'bg-green-100 text-green-700' : 
                  execution.status === 'failed' ? 'bg-red-100 text-red-700' : 'bg-yellow-100 text-yellow-700'
                }`}>
                  {execution.status === 'passed' ? '通过' : execution.status === 'failed' ? '失败' : '阻塞'}
                </span>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-lg p-12 text-center border border-slate-200">
          <Play size={48} className="mx-auto text-slate-300 mb-4" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">
            {filterStatus ? '未找到匹配的执行记录' : '还没有执行记录'}
          </h3>
          <p className="text-slate-500 mb-4">
            {filterStatus ? '尝试其他筛选条件' : '开始执行测试用例以查看记录'}
          </p>
          <Link
            to="/cases"
            className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
          >
            <Play size={18} />
            <span>开始测试</span>
          </Link>
        </div>
      )}
    </div>
  );
}
