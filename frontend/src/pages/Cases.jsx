import { useState, useEffect } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { Plus, Search, Play, Copy, Trash2, FileText, ChevronDown, Eye } from 'lucide-react';
import api from '../api';

export default function Cases() {
  const [cases, setCases] = useState([]);
  const [projects, setProjects] = useState([]);
  const [modules, setModules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedProject, setSelectedProject] = useState('');
  const [selectedModule, setSelectedModule] = useState('');
  const [selectedCases, setSelectedCases] = useState([]);
  const [showBatchDeleteModal, setShowBatchDeleteModal] = useState(false);
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  useEffect(() => {
    const projectId = searchParams.get('project_id');
    if (projectId) {
      setSelectedProject(projectId);
    }
    fetchProjects();
  }, [searchParams]);

  const fetchProjects = async () => {
    try {
      const response = await api.get('/projects');
      const projectList = response.data || [];
      setProjects(projectList);

      if (projectList.length > 0 && !selectedProject) {
        setSelectedProject(projectList[0].id.toString());
      }
    } catch (error) {
      console.error('获取项目列表失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchCases = async (projectId) => {
    if (!projectId) {
      setCases([]);
      return;
    }
    try {
      const response = await api.get(`/cases?project_id=${projectId}`);
      setCases(response.data || []);
    } catch (error) {
      console.error('获取用例列表失败:', error);
      setCases([]);
    }
  };

  useEffect(() => {
    if (selectedProject) {
      fetchCases(selectedProject);
      fetchModules(selectedProject);
    } else {
      setCases([]);
      setModules([]);
    }
  }, [selectedProject]);

  const fetchModules = async (projectId) => {
    try {
      const response = await api.get(`/modules?project_id=${projectId}`);
      setModules(response.data || []);
    } catch (error) {
      console.error('获取模块失败:', error);
      setModules([]);
    }
  };

  const handleExecute = async (caseId) => {
    try {
      await api.post('/executions', { case_id: caseId });
      alert('执行成功！');
      fetchCases(selectedProject);
    } catch (error) {
      alert(error.response?.data?.error || '执行失败');
    }
  };

  const handleClone = async (caseId) => {
    try {
      await api.post(`/cases/${caseId}/clone`);
      alert('克隆成功！');
      fetchCases(selectedProject);
    } catch (error) {
      alert(error.response?.data?.error || '克隆失败');
    }
  };

  const handleDelete = async (caseId) => {
    if (!window.confirm('确定要删除这个用例吗？')) return;
    try {
      await api.delete(`/cases/${caseId}`);
      fetchCases(selectedProject);
    } catch (error) {
      alert(error.response?.data?.error || '删除失败');
    }
  };

  const handleBatchDelete = async () => {
    if (selectedCases.length === 0) return;
    if (!window.confirm(`确定要删除选中的 ${selectedCases.length} 个用例吗？`)) return;
    try {
      await api.post('/cases/bulk_delete', { case_ids: selectedCases });
      setShowBatchDeleteModal(false);
      setSelectedCases([]);
      fetchCases(selectedProject);
    } catch (error) {
      alert(error.response?.data?.error || '批量删除失败');
    }
  };

  const handleSelectAll = (e) => {
    if (e.target.checked) {
      setSelectedCases(filteredCases.map(c => c.id));
    } else {
      setSelectedCases([]);
    }
  };

  const handleSelectCase = (caseId) => {
    setSelectedCases(prev =>
      prev.includes(caseId)
        ? prev.filter(id => id !== caseId)
        : [...prev, caseId]
    );
  };

  const filteredCases = cases.filter(c => {
    const matchesSearch = c.title?.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         c.case_no?.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesModule = !selectedModule || c.module_id?.toString() === selectedModule;
    return matchesSearch && matchesModule;
  });

  const getPriorityBadge = (priority) => {
    const badges = {
      P0: 'bg-red-100 text-red-700',
      P1: 'bg-orange-100 text-orange-700',
      P2: 'bg-yellow-100 text-yellow-700',
      P3: 'bg-green-100 text-green-700',
      P4: 'bg-blue-100 text-blue-700',
    };
    return badges[priority] || badges.P2;
  };

  const getStatusBadge = (status) => {
    const badges = {
      draft: 'bg-slate-100 text-slate-700',
      active: 'bg-emerald-100 text-emerald-700',
      archived: 'bg-gray-100 text-gray-700',
    };
    return badges[status] || badges.draft;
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
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">测试用例</h1>
          <p className="text-slate-500 mt-1">管理所有测试用例</p>
        </div>
        <Link
          to="/cases/create"
          className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-xl hover:shadow-lg transition-all"
        >
          <Plus size={18} />
          <span className="font-medium">新建用例</span>
        </Link>
      </div>

      <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-200">
        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1 relative">
            <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="搜索用例名称或编号..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
            />
          </div>
          <div className="flex gap-3">
            <div className="relative">
              <select
                value={selectedProject}
                onChange={(e) => setSelectedProject(e.target.value)}
                className="appearance-none px-4 py-2.5 pr-10 rounded-xl border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white min-w-[160px]"
              >
                <option value="">全部项目</option>
                {projects.map(p => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
              <ChevronDown size={16} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" />
            </div>
            {selectedProject && (
              <div className="relative">
                <select
                  value={selectedModule}
                  onChange={(e) => setSelectedModule(e.target.value)}
                  className="appearance-none px-4 py-2.5 pr-10 rounded-xl border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-white min-w-[140px]"
                >
                  <option value="">全部模块</option>
                  {modules.map(m => (
                    <option key={m.id} value={m.id}>{m.name}</option>
                  ))}
                </select>
                <ChevronDown size={16} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" />
              </div>
            )}
          </div>
        </div>

        {selectedCases.length > 0 && (
          <div className="mt-4 p-3 bg-purple-50 rounded-xl flex items-center justify-between">
            <p className="text-sm text-purple-700 font-medium">
              已选择 {selectedCases.length} 个用例
            </p>
            <button
              onClick={() => setShowBatchDeleteModal(true)}
              className="px-3 py-1.5 bg-red-500 hover:bg-red-600 text-white text-sm font-medium rounded-lg transition-colors flex items-center gap-1"
            >
              <Trash2 size={14} />
              批量删除
            </button>
          </div>
        )}
      </div>

      {filteredCases.length > 0 ? (
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-3 text-left">
                    <input
                      type="checkbox"
                      checked={selectedCases.length === filteredCases.length && filteredCases.length > 0}
                      onChange={handleSelectAll}
                      className="w-4 h-4 rounded border-slate-300 text-purple-600 focus:ring-purple-500"
                    />
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">用例编号</th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">用例名称</th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">优先级</th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">状态</th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">创建时间</th>
                  <th className="px-6 py-3 text-right text-xs font-semibold text-slate-600 uppercase tracking-wider">操作</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {filteredCases.map((testCase) => (
                  <tr key={testCase.id} className="hover:bg-slate-50 transition-colors">
                    <td className="px-6 py-4">
                      <input
                        type="checkbox"
                        checked={selectedCases.includes(testCase.id)}
                        onChange={() => handleSelectCase(testCase.id)}
                        className="w-4 h-4 rounded border-slate-300 text-purple-600 focus:ring-purple-500"
                      />
                    </td>
                    <td className="px-6 py-4 text-sm font-mono text-purple-600">{testCase.case_no}</td>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
                          <FileText size={18} className="text-white" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-slate-900">{testCase.title}</p>
                          <p className="text-xs text-slate-500">{testCase.project?.name || '未分配'}</p>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`px-3 py-1 rounded-lg text-xs font-medium ${getPriorityBadge(testCase.priority)}`}>
                        {testCase.priority || 'P2'}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusBadge(testCase.status)}`}>
                        {testCase.status === 'draft' ? '草稿' : testCase.status === 'active' ? '激活' : '已归档'}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-500">
                      {testCase.created_at ? new Date(testCase.created_at).toLocaleDateString('zh-CN') : '-'}
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center justify-end gap-2">
                        <button
                          onClick={() => handleExecute(testCase.id)}
                          className="p-2 text-emerald-600 hover:bg-emerald-50 rounded-lg transition-all"
                          title="执行"
                        >
                          <Play size={18} />
                        </button>
                        <button
                          className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-all"
                          title="查看"
                        >
                          <Eye size={18} />
                        </button>
                        <button
                          onClick={() => handleClone(testCase.id)}
                          className="p-2 text-purple-600 hover:bg-purple-50 rounded-lg transition-all"
                          title="克隆"
                        >
                          <Copy size={18} />
                        </button>
                        <button
                          onClick={() => handleDelete(testCase.id)}
                          className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition-all"
                          title="删除"
                        >
                          <Trash2 size={18} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-2xl p-16 text-center border border-slate-200">
          <div className="w-20 h-20 bg-slate-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
            <FileText size={40} className="text-slate-400" />
          </div>
          <h3 className="text-lg font-semibold text-slate-900 mb-2">
            {searchTerm || selectedModule ? '未找到匹配的用例' : '还没有测试用例'}
          </h3>
          <p className="text-slate-500 mb-6">
            {searchTerm || selectedModule ? '尝试调整搜索条件' : '选择一个项目并创建第一个测试用例'}
          </p>
          {!searchTerm && !selectedModule && selectedProject && (
            <Link
              to="/cases/create"
              className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-500 text-white font-medium rounded-xl hover:shadow-lg transition-all"
            >
              <Plus size={20} />
              创建第一个用例
            </Link>
          )}
        </div>
      )}

      {showBatchDeleteModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className="bg-white rounded-2xl w-full max-w-sm p-6 shadow-2xl">
            <h2 className="text-lg font-bold text-slate-900 mb-2">确认批量删除</h2>
            <p className="text-slate-600 mb-6">
              确定要删除选中的 {selectedCases.length} 个用例吗？此操作不可撤销。
            </p>
            <div className="flex gap-3">
              <button
                onClick={() => setShowBatchDeleteModal(false)}
                className="flex-1 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl transition-colors font-medium"
              >
                取消
              </button>
              <button
                onClick={handleBatchDelete}
                className="flex-1 py-2.5 bg-red-500 hover:bg-red-600 text-white rounded-xl transition-colors font-medium"
              >
                确认删除
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
