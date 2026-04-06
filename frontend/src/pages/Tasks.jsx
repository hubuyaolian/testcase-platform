import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, FileText, Play, MoreHorizontal, Search, Filter, Calendar, Clock, CheckCircle, AlertCircle, ArrowRight, Trash2, Edit2 } from 'lucide-react';
import api from '../api';

export default function Tasks() {
  const [tasks, setTasks] = useState([]);
  const [activeTab, setActiveTab] = useState('all');
  const [loading, setLoading] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [createType, setCreateType] = useState('design');
  const navigate = useNavigate();

  useEffect(() => {
    loadTasks();
  }, [activeTab]);

  const loadTasks = async () => {
    setLoading(true);
    try {
      const response = await api.get('/tasks');
      let tasksList = response.data.tasks || [];
      
      if (activeTab === 'design') {
        tasksList = tasksList.filter(t => t.type === 'design');
      } else if (activeTab === 'execution') {
        tasksList = tasksList.filter(t => t.type === 'execution');
      }
      
      setTasks(tasksList);
    } catch (error) {
      console.error('加载任务失败:', error);
      setTasks([]);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending': return 'bg-gray-100 text-gray-700';
      case 'in_progress': return 'bg-blue-100 text-blue-700';
      case 'completed': return 'bg-green-100 text-green-700';
      case 'cancelled': return 'bg-red-100 text-red-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'pending': return '待开始';
      case 'in_progress': return '进行中';
      case 'completed': return '已完成';
      case 'cancelled': return '已取消';
      default: return status;
    }
  };

  const getTypeIcon = (type) => {
    return type === 'design' ? (
      <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center">
        <FileText size={20} className="text-purple-600" />
      </div>
    ) : (
      <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
        <Play size={20} className="text-green-600" />
      </div>
    );
  };

  const getTypeText = (type) => {
    return type === 'design' ? '用例设计任务' : '用例执行任务';
  };

  const handleCreateTask = (type) => {
    setCreateType(type);
    setShowCreateModal(true);
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">测试任务</h1>
          <p className="text-gray-500 mt-1">管理用例设计和执行任务</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={() => handleCreateTask('design')}
            className="inline-flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
          >
            <FileText size={18} />
            <span>用例设计任务</span>
          </button>
          <button
            onClick={() => handleCreateTask('execution')}
            className="inline-flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
          >
            <Play size={18} />
            <span>用例执行任务</span>
          </button>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-200">
        <div className="border-b border-gray-200">
          <div className="flex gap-1 px-4 pt-4">
            <button
              onClick={() => setActiveTab('all')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                activeTab === 'all'
                  ? 'bg-blue-50 text-blue-600'
                  : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              全部任务
            </button>
            <button
              onClick={() => setActiveTab('design')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                activeTab === 'design'
                  ? 'bg-purple-50 text-purple-600'
                  : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              用例设计
            </button>
            <button
              onClick={() => setActiveTab('execution')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                activeTab === 'execution'
                  ? 'bg-green-50 text-green-600'
                  : 'text-gray-600 hover:bg-gray-50'
              }`}
            >
              用例执行
            </button>
          </div>
        </div>

        <div className="p-6">
          {loading ? (
            <div className="text-center py-12 text-gray-500">加载中...</div>
          ) : tasks.length === 0 ? (
            <div className="text-center py-12">
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <FileText size={32} className="text-gray-400" />
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">暂无任务</h3>
              <p className="text-gray-500 mb-6">创建您的第一个测试任务</p>
              <div className="flex gap-3 justify-center">
                <button
                  onClick={() => handleCreateTask('design')}
                  className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
                >
                  创建用例设计任务
                </button>
                <button
                  onClick={() => handleCreateTask('execution')}
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                >
                  创建用例执行任务
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              {tasks.map((task) => (
                <div
                  key={task.id}
                  className="border border-gray-200 rounded-lg p-4 hover:border-blue-300 transition-colors cursor-pointer"
                  onClick={() => navigate(`/tasks/${task.id}`)}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start gap-4">
                      {getTypeIcon(task.type)}
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                          <h3 className="text-lg font-semibold text-gray-900">{task.name}</h3>
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(task.status)}`}>
                            {getStatusText(task.status)}
                          </span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 rounded-full text-xs font-medium">
                            {getTypeText(task.type)}
                          </span>
                        </div>
                        <p className="text-gray-600 mb-3">{task.description}</p>
                        <div className="flex items-center gap-6 text-sm text-gray-500">
                          <div className="flex items-center gap-2">
                            <Calendar size={16} />
                            <span>创建于 {task.created_at}</span>
                          </div>
                          {task.type === 'design' && (
                            <div className="flex items-center gap-2">
                              <FileText size={16} />
                              <span>{task.cases_count || 0} 个用例</span>
                            </div>
                          )}
                          {task.type === 'execution' && (
                            <>
                              <div className="flex items-center gap-2">
                                <Play size={16} />
                                <span>关联 {task.linked_task_id ? '设计任务' : '用例库'}</span>
                              </div>
                              <div className="flex items-center gap-2">
                                <CheckCircle size={16} className="text-green-500" />
                                <span>{task.passed_count || 0}</span>
                                <AlertCircle size={16} className="text-red-500" />
                                <span>{task.failed_count || 0}</span>
                              </div>
                            </>
                          )}
                        </div>
                      </div>
                    </div>
                    <button
                      onClick={(e) => e.stopPropagation()}
                      className="p-2 text-gray-400 hover:text-gray-600"
                    >
                      <MoreHorizontal size={20} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {showCreateModal && (
        <CreateTaskModal
          type={createType}
          onClose={() => setShowCreateModal(false)}
          onSuccess={() => {
            setShowCreateModal(false);
            loadTasks();
          }}
        />
      )}
    </div>
  );
}

function CreateTaskModal({ type, onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    project_id: '',
    linked_task_id: '',
    due_date: '',
  });
  const [projects, setProjects] = useState([]);
  const [designTasks, setDesignTasks] = useState([]);
  const [cases, setCases] = useState([]);
  const [selectedCases, setSelectedCases] = useState([]);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState(1);
  const navigate = useNavigate();

  useEffect(() => {
    loadProjects();
    if (type === 'execution') {
      loadDesignTasks();
    }
  }, []);

  const loadProjects = async () => {
    try {
      const response = await api.get('/projects');
      const projectList = Array.isArray(response.data) ? response.data : response.data.projects || [];
      setProjects(projectList);
      if (projectList.length > 0) {
        setFormData(prev => ({ ...prev, project_id: projectList[0].id.toString() }));
      }
    } catch (error) {
      console.error('获取项目失败:', error);
    }
  };

  const loadDesignTasks = async () => {
    try {
      const response = await api.get('/tasks');
      const tasks = (response.data.tasks || []).filter(t => t.type === 'design' && t.status === 'completed');
      setDesignTasks(tasks);
    } catch (error) {
      console.error('获取设计任务失败:', error);
    }
  };

  const loadCases = async () => {
    if (!formData.project_id) return;
    try {
      const response = await api.get('/cases', {
        params: { project_id: formData.project_id }
      });
      setCases(response.data || []);
    } catch (error) {
      console.error('获取用例失败:', error);
    }
  };

  const handleSubmit = async () => {
    if (!formData.name.trim()) {
      alert('请输入任务名称');
      return;
    }

    if (!formData.project_id) {
      alert('请选择项目');
      return;
    }

    setLoading(true);
    try {
      const taskData = {
        name: formData.name,
        description: formData.description,
        type: type,
        project_id: parseInt(formData.project_id),
        linked_task_id: formData.linked_task_id ? parseInt(formData.linked_task_id) : null,
        due_date: formData.due_date || null,
      };

      const response = await api.post('/tasks', taskData);
      const taskId = response.data.id;

      if (type === 'design' && selectedCases.length > 0) {
        await api.post(`/tasks/${taskId}/cases`, {
          case_ids: selectedCases
        });
      }

      alert('任务创建成功！');
      navigate(`/tasks/${taskId}`);
      onSuccess();
    } catch (error) {
      alert(error.response?.data?.error || '创建失败');
    } finally {
      setLoading(false);
    }
  };

  const toggleCaseSelection = (caseId) => {
    setSelectedCases(prev =>
      prev.includes(caseId)
        ? prev.filter(id => id !== caseId)
        : [...prev, caseId]
    );
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-gray-900">
              创建{type === 'design' ? '用例设计任务' : '用例执行任务'}
            </h2>
            <p className="text-sm text-gray-500 mt-1">
              {step === 1 ? '填写任务基本信息' : '选择关联用例'}
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            ✕
          </button>
        </div>

        <div className="p-6">
          {step === 1 && (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  任务名称 *
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="输入任务名称"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  任务描述
                </label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                  rows="3"
                  placeholder="输入任务描述"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  选择项目 *
                </label>
                <select
                  value={formData.project_id}
                  onChange={(e) => {
                    setFormData({ ...formData, project_id: e.target.value });
                    loadCases();
                  }}
                  className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">请选择项目</option>
                  {projects.map(p => (
                    <option key={p.id} value={p.id}>{p.name}</option>
                  ))}
                </select>
              </div>

              {type === 'execution' && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    关联设计任务
                  </label>
                  <select
                    value={formData.linked_task_id}
                    onChange={(e) => setFormData({ ...formData, linked_task_id: e.target.value })}
                    className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="">从用例库选择</option>
                    {designTasks.map(t => (
                      <option key={t.id} value={t.id}>{t.name}</option>
                    ))}
                  </select>
                  <p className="text-xs text-gray-500 mt-1">
                    可以关联一个已完成的设计任务，也可以直接从用例库选择
                  </p>
                </div>
              )}

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  截止日期
                </label>
                <input
                  type="date"
                  value={formData.due_date}
                  onChange={(e) => setFormData({ ...formData, due_date: e.target.value })}
                  className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-4">
              {!formData.linked_task_id && formData.project_id && (
                <>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-medium text-gray-900">选择用例</h3>
                    <div className="text-sm text-gray-500">
                      已选择 {selectedCases.length} 个用例
                    </div>
                  </div>

                  <div className="max-h-96 overflow-y-auto border border-gray-200 rounded-lg">
                    {cases.length === 0 ? (
                      <div className="text-center py-8 text-gray-500">
                        暂无用例，请先在用例库中创建用例
                      </div>
                    ) : (
                      <div className="divide-y divide-gray-200">
                        {cases.map(c => (
                          <label
                            key={c.id}
                            className="flex items-start gap-3 p-3 hover:bg-gray-50 cursor-pointer"
                          >
                            <input
                              type="checkbox"
                              checked={selectedCases.includes(c.id)}
                              onChange={() => toggleCaseSelection(c.id)}
                              className="mt-1 w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                            />
                            <div className="flex-1">
                              <div className="font-medium text-gray-900">{c.title}</div>
                              <div className="text-sm text-gray-500 mt-1">
                                优先级: {c.priority} | 编号: {c.case_no}
                              </div>
                            </div>
                          </label>
                        ))}
                      </div>
                    )}
                  </div>
                </>
              )}

              {formData.linked_task_id && (
                <div className="text-center py-8">
                  <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <CheckCircle size={24} className="text-green-600" />
                  </div>
                  <h3 className="font-medium text-gray-900 mb-2">任务将关联设计任务中的用例</h3>
                  <p className="text-sm text-gray-500">
                    用例将自动从关联的设计任务中同步，无需额外选择
                  </p>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="sticky bottom-0 bg-gray-50 border-t border-gray-200 px-6 py-4 flex items-center justify-between">
          <div className="flex gap-3">
            {step === 2 && (
              <button
                onClick={() => setStep(1)}
                className="px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
              >
                上一步
              </button>
            )}
          </div>
          <div className="flex gap-3">
            <button
              onClick={onClose}
              className="px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
            >
              取消
            </button>
            {step === 1 ? (
              <button
                onClick={() => {
                  if (type === 'design') {
                    setStep(2);
                  } else {
                    handleSubmit();
                  }
                }}
                className={`px-6 py-2 rounded-lg text-white font-medium transition-colors ${
                  type === 'design'
                    ? 'bg-purple-600 hover:bg-purple-700'
                    : 'bg-green-600 hover:bg-green-700'
                }`}
              >
                {type === 'design' ? '下一步' : '创建任务'}
              </button>
            ) : (
              <button
                onClick={handleSubmit}
                disabled={loading}
                className={`px-6 py-2 rounded-lg text-white font-medium transition-colors disabled:opacity-50 ${
                  type === 'design'
                    ? 'bg-purple-600 hover:bg-purple-700'
                    : 'bg-green-600 hover:bg-green-700'
                }`}
              >
                {loading ? '创建中...' : '创建任务'}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
