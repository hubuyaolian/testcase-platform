import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, Trash2, ArrowLeft, Save } from 'lucide-react';
import api from '../api';

export default function CaseCreate() {
  const [cases, setCases] = useState(
    Array.from({ length: 5 }, () => ({
      title: '',
      priority: 'P2',
      steps: '',
      expected_result: '',
    }))
  );
  const [projects, setProjects] = useState([]);
  const [selectedProject, setSelectedProject] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchProjects();
  }, []);

  const fetchProjects = async () => {
    try {
      const response = await api.get('/projects');
      const projectList = Array.isArray(response.data) ? response.data : response.data.projects || [];
      setProjects(projectList);
      if (projectList.length > 0) {
        setSelectedProject(projectList[0].id.toString());
      }
    } catch (error) {
      console.error('获取项目失败:', error);
    }
  };

  const handleAddRow = () => {
    setCases([...cases, {
      title: '',
      priority: 'P2',
      steps: '',
      expected_result: '',
    }]);
  };

  const handleRemoveRow = (index) => {
    if (cases.length > 1) {
      setCases(cases.filter((_, i) => i !== index));
    }
  };

  const handleCaseChange = (index, field, value) => {
    const newCases = [...cases];
    newCases[index][field] = value;
    setCases(newCases);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!selectedProject) {
      alert('请先选择项目');
      return;
    }
    
    const validCases = cases.filter(c => c.title.trim());
    if (validCases.length === 0) {
      alert('请至少填写一个用例标题');
      return;
    }

    setLoading(true);
    try {
      for (const testCase of validCases) {
        await api.post('/cases', {
          title: testCase.title,
          steps: testCase.steps,
          expected_result: testCase.expected_result,
          priority: testCase.priority,
          project_id: parseInt(selectedProject),
        });
      }
      alert(`成功创建 ${validCases.length} 个用例！`);
      navigate('/cases');
    } catch (error) {
      alert(error.response?.data?.error || '创建失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-full mx-auto space-y-6 animate-fade-in">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/cases')}
            className="w-10 h-10 rounded-lg bg-white border border-gray-200 flex items-center justify-center text-gray-600 hover:bg-gray-50 transition-colors"
          >
            <ArrowLeft size={20} />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">批量创建用例</h1>
            <p className="text-gray-500 mt-1">在线表格编辑模式，支持批量添加和编辑</p>
          </div>
        </div>
        <button
          type="button"
          onClick={handleAddRow}
          className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
        >
          <Plus size={18} />
          <span>添加更多用例</span>
        </button>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="overflow-y-auto" style={{ maxHeight: 'calc(100vh - 320px)' }}>
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200 sticky top-0 z-10">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                  用例标题 *
                </th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider w-32">
                  优先级
                </th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                  测试步骤
                </th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                  预期结果
                </th>
                <th className="px-4 py-3 text-center text-xs font-semibold text-gray-700 uppercase tracking-wider w-20">
                  操作
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {cases.map((testCase, index) => (
                <tr key={index} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3">
                    <input
                      type="text"
                      value={testCase.title}
                      onChange={(e) => handleCaseChange(index, 'title', e.target.value)}
                      className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                      placeholder="输入用例标题"
                    />
                  </td>
                  <td className="px-4 py-3">
                    <select
                      value={testCase.priority}
                      onChange={(e) => handleCaseChange(index, 'priority', e.target.value)}
                      className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                    >
                      <option value="P0">P0 - 紧急</option>
                      <option value="P1">P1 - 高</option>
                      <option value="P2">P2 - 中</option>
                      <option value="P3">P3 - 低</option>
                      <option value="P4">P4 - 最低</option>
                    </select>
                  </td>
                  <td className="px-4 py-3 min-w-[250px]">
                    <textarea
                      value={testCase.steps}
                      onChange={(e) => handleCaseChange(index, 'steps', e.target.value)}
                      className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none"
                      rows="3"
                      placeholder="输入测试步骤"
                    />
                  </td>
                  <td className="px-4 py-3 min-w-[250px]">
                    <textarea
                      value={testCase.expected_result}
                      onChange={(e) => handleCaseChange(index, 'expected_result', e.target.value)}
                      className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none"
                      rows="3"
                      placeholder="输入预期结果"
                    />
                  </td>
                  <td className="px-4 py-3 text-center">
                    {cases.length > 1 && (
                      <button
                        type="button"
                        onClick={() => handleRemoveRow(index)}
                        className="p-2 text-red-600 hover:text-red-700 hover:bg-red-50 rounded-lg transition-colors"
                      >
                        <Trash2 size={16} />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="bg-gray-50 px-6 py-4 border-t border-gray-200">
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              选择项目 *
            </label>
            <select
              value={selectedProject}
              onChange={(e) => setSelectedProject(e.target.value)}
              className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
            >
              <option value="">请选择项目</option>
              {projects.map(p => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>
          
          <div className="flex items-center justify-between">
            <div className="text-sm text-gray-600">
              共 <span className="font-semibold text-gray-900">{cases.length}</span> 条用例，
              已填写 <span className="font-semibold text-blue-600">{cases.filter(c => c.title.trim()).length}</span> 条
            </div>
            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => navigate('/cases')}
                className="px-6 py-2.5 bg-white border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50 transition-colors"
              >
                取消
              </button>
              <button
                type="submit"
                disabled={loading}
                onClick={handleSubmit}
                className="px-8 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 flex items-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    <span>创建中...</span>
                  </>
                ) : (
                  <>
                    <Save size={18} />
                    <span>保存全部用例</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
