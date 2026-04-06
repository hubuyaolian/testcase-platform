import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { BarChart3, PieChart, TrendingUp, Download, FileText } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';
import api from '../api';

export default function Reports() {
  const [summary, setSummary] = useState({});
  const [trendData, setTrendData] = useState([]);
  const [projectStats, setProjectStats] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('summary');

  useEffect(() => {
    fetchReportData();
  }, []);

  const fetchReportData = async () => {
    try {
      const [summaryRes, reportsRes] = await Promise.all([
        api.get('/reports/summary'),
        api.get('/reports/trend'),
      ]);

      setSummary(summaryRes.data || {});
      setTrendData(reportsRes.data?.daily_stats || []);

      const projectsRes = await api.get('/projects');
      const projects = Array.isArray(projectsRes.data) ? projectsRes.data : projectsRes.data.projects || [];

      const projectStatsData = await Promise.all(
        projects.map(async (project) => {
          try {
            const casesRes = await api.get(`/cases?project_id=${project.id}`);
            return {
              name: project.name,
              cases: Array.isArray(casesRes.data) ? casesRes.data.length : (casesRes.data.cases?.length || 0),
              key: project.key,
            };
          } catch {
            return { name: project.name, cases: 0, key: project.key };
          }
        })
      );

      setProjectStats(projectStatsData);
    } catch (error) {
      console.error('获取报告数据失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'summary', label: '总览', icon: BarChart3 },
    { id: 'trend', label: '趋势', icon: TrendingUp },
    { id: 'projects', label: '项目', icon: FileText },
  ];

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
          <h1 className="text-2xl font-bold text-slate-900">测试报告</h1>
          <p className="text-slate-500 mt-1">全面了解测试执行情况</p>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors">
          <Download size={18} />
          <span className="font-medium">导出报告</span>
        </button>
      </div>

      {/* Tab切换 */}
      <div className="flex gap-2">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-colors ${
                activeTab === tab.id
                  ? 'bg-blue-600 text-white'
                  : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
              }`}
            >
              <Icon size={18} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* 总览Tab */}
      {activeTab === 'summary' && (
        <div className="space-y-6">
          {/* 统计卡片 */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-gradient-to-br from-green-500 to-emerald-600 rounded-lg p-6 text-white">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-3xl font-bold">{summary.passed || 0}</p>
                  <p className="text-sm text-white/80 mt-1">通过用例</p>
                </div>
                <div className="p-3 bg-white/20 rounded-lg">
                  <BarChart3 size={24} />
                </div>
              </div>
            </div>

            <div className="bg-gradient-to-br from-red-500 to-rose-600 rounded-lg p-6 text-white">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-3xl font-bold">{summary.failed || 0}</p>
                  <p className="text-sm text-white/80 mt-1">失败用例</p>
                </div>
                <div className="p-3 bg-white/20 rounded-lg">
                  <BarChart3 size={24} />
                </div>
              </div>
            </div>

            <div className="bg-gradient-to-br from-yellow-500 to-amber-600 rounded-lg p-6 text-white">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-3xl font-bold">{summary.blocked || 0}</p>
                  <p className="text-sm text-white/80 mt-1">阻塞用例</p>
                </div>
                <div className="p-3 bg-white/20 rounded-lg">
                  <BarChart3 size={24} />
                </div>
              </div>
            </div>
          </div>

          {/* 项目统计 */}
          <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
            <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
              <PieChart size={20} className="text-purple-600" />
              项目用例统计
            </h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={projectStats}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip />
                <Bar dataKey="cases" fill="#3b82f6" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* 趋势Tab */}
      {activeTab === 'trend' && (
        <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
          <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <TrendingUp size={20} className="text-blue-600" />
            测试趋势
          </h3>
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} />
              <YAxis stroke="#94a3b8" fontSize={12} />
              <Tooltip />
              <Line type="monotone" dataKey="passed" stroke="#22c55e" strokeWidth={3} dot={{ fill: '#22c55e', strokeWidth: 2 }} name="通过" />
              <Line type="monotone" dataKey="failed" stroke="#ef4444" strokeWidth={3} dot={{ fill: '#ef4444', strokeWidth: 2 }} name="失败" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* 项目Tab */}
      {activeTab === 'projects' && (
        <div className="bg-white rounded-lg p-6 shadow-sm border border-slate-200">
          <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <FileText size={20} className="text-blue-600" />
            项目详情
          </h3>
          <div className="space-y-4">
            {projectStats.map((project) => (
              <div key={project.name} className="flex items-center justify-between p-4 bg-slate-50 rounded-lg">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-500 rounded-lg flex items-center justify-center text-white font-bold">
                    {project.key?.slice(0, 2).toUpperCase() || 'PR'}
                  </div>
                  <div>
                    <p className="font-medium text-slate-900">{project.name}</p>
                    <p className="text-sm text-slate-500">{project.key}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-2xl font-bold text-slate-900">{project.cases}</p>
                  <p className="text-sm text-slate-500">用例</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
