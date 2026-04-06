import { useEffect, useState } from 'react';
import { FileText, FolderKanban, CheckCircle, AlertCircle, TrendingUp, Plus, MoreHorizontal, Filter, Calendar, Clock } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';
import { projectsApi, casesApi, reportsApi } from '../api';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

const priorityData = [
  { name: 'P0', value: 5, color: '#ef4444' },
  { name: 'P1', value: 12, color: '#f59e0b' },
  { name: 'P2', value: 28, color: '#3b82f6' },
  { name: 'P3', value: 18, color: '#8b5cf6' },
  { name: 'P4', value: 10, color: '#10b981' },
];

const executionData = [
  { name: '周一', passed: 45, failed: 8, blocked: 3 },
  { name: '周二', passed: 52, failed: 5, blocked: 2 },
  { name: '周三', passed: 38, failed: 12, blocked: 5 },
  { name: '周四', passed: 60, failed: 4, blocked: 1 },
  { name: '周五', passed: 55, failed: 7, blocked: 2 },
  { name: '周六', passed: 28, failed: 3, blocked: 1 },
  { name: '周日', passed: 22, failed: 2, blocked: 0 },
];

const recentActivities = [
  { id: 1, user: '张明', action: '创建了新测试用例', target: '登录流程', time: '2分钟前', type: 'case' },
  { id: 2, user: '李华', action: '执行了测试套件', target: '支付集成', time: '15分钟前', type: 'execution' },
  { id: 3, user: '王强', action: '报告了缺陷', target: '结算错误 #124', time: '1小时前', type: 'defect' },
  { id: 4, user: '陈丽', action: '更新了测试用例', target: '用户资料', time: '2小时前', type: 'case' },
  { id: 5, user: '刘伟', action: '创建了项目', target: '移动应用 V2', time: '3小时前', type: 'project' },
];

const myTasks = [
  { id: 1, title: '审核登录测试用例', priority: 'P1', status: '进行中', dueDate: '今天', assignee: '张明' },
  { id: 2, title: '编写结账API测试', priority: 'P0', status: '待办', dueDate: '明天', assignee: '张明' },
  { id: 3, title: '更新回归测试套件', priority: 'P2', status: '进行中', dueDate: '12月20日', assignee: '张明' },
  { id: 4, title: '验证缺陷修复 #124', priority: 'P1', status: '待办', dueDate: '12月22日', assignee: '张明' },
];

function Dashboard() {
  const [stats, setStats] = useState({
    totalCases: 0,
    totalProjects: 0,
    passedToday: 0,
    openDefects: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [projectsRes, casesRes, summaryRes] = await Promise.all([
          projectsApi.list(),
          casesApi.list({ project_id: 1 }),
          reportsApi.summary(),
        ]);

        setStats({
          totalCases: casesRes.data?.length || 73,
          totalProjects: projectsRes.data?.length || 5,
          passedToday: 245,
          openDefects: 12,
        });
      } catch (error) {
        console.error('获取仪表盘数据失败:', error);
        setStats({
          totalCases: 73,
          totalProjects: 5,
          passedToday: 245,
          openDefects: 12,
        });
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const statCards = [
    { title: '总用例数', value: stats.totalCases, icon: FileText, color: 'from-blue-500 to-blue-600', bg: 'bg-blue-50' },
    { title: '总项目数', value: stats.totalProjects, icon: FolderKanban, color: 'from-purple-500 to-purple-600', bg: 'bg-purple-50' },
    { title: '今日通过', value: stats.passedToday, icon: CheckCircle, color: 'from-green-500 to-green-600', bg: 'bg-green-50' },
    { title: '未解决缺陷', value: stats.openDefects, icon: AlertCircle, color: 'from-orange-500 to-orange-600', bg: 'bg-orange-50' },
  ];

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'P0': return 'bg-red-100 text-red-700';
      case 'P1': return 'bg-orange-100 text-orange-700';
      case 'P2': return 'bg-blue-100 text-blue-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case '进行中': return 'bg-blue-100 text-blue-700';
      case '待办': return 'bg-gray-100 text-gray-700';
      case '已完成': return 'bg-green-100 text-green-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-gray-500">加载中...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">欢迎回来，张明！</h1>
          <p className="text-gray-500 mt-1">以下是您项目今天的概况。</p>
        </div>
        <button className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
          <Plus size={18} />
          <span>新建测试用例</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((card, index) => {
          const Icon = card.icon;
          return (
            <div key={index} className="bg-white rounded-xl border border-gray-200 p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">{card.title}</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">{card.value}</p>
                </div>
                <div className={`w-12 h-12 ${card.bg} rounded-lg flex items-center justify-center`}>
                  <Icon size={24} className={card.color.replace('from-', 'text-').replace(' to-.*', '')} />
                </div>
              </div>
              <div className="mt-4 flex items-center gap-2 text-sm">
                <TrendingUp size={16} className="text-green-500" />
                <span className="text-green-600 font-medium">+12%</span>
                <span className="text-gray-500">较上周</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900">按优先级分布的测试用例</h3>
            <button className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-50">
              <MoreHorizontal size={18} />
            </button>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={priorityData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {priorityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900">执行趋势</h3>
            <button className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-50">
              <MoreHorizontal size={18} />
            </button>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={executionData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e5e7eb" />
                <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#6b7280', fontSize: 12 }} />
                <YAxis axisLine={false} tickLine={false} tick={{ fill: '#6b7280', fontSize: 12 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px' }}
                />
                <Legend />
                <Bar dataKey="passed" fill="#10b981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="failed" fill="#ef4444" radius={[4, 4, 0, 0]} />
                <Bar dataKey="blocked" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900">最近活动</h3>
            <button className="text-sm text-blue-600 hover:text-blue-700 font-medium">查看全部</button>
          </div>
          <div className="space-y-4">
            {recentActivities.map((activity) => (
              <div key={activity.id} className="flex items-start gap-4 p-4 rounded-lg hover:bg-gray-50 transition-colors">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${
                  activity.type === 'case' ? 'bg-blue-100' :
                  activity.type === 'execution' ? 'bg-green-100' :
                  activity.type === 'defect' ? 'bg-red-100' : 'bg-purple-100'
                }`}>
                  {activity.type === 'case' && <FileText size={18} className="text-blue-600" />}
                  {activity.type === 'execution' && <CheckCircle size={18} className="text-green-600" />}
                  {activity.type === 'defect' && <AlertCircle size={18} className="text-red-600" />}
                  {activity.type === 'project' && <FolderKanban size={18} className="text-purple-600" />}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-gray-900">
                    <span className="font-medium">{activity.user}</span>
                    <span className="text-gray-600"> {activity.action} </span>
                    <span className="font-medium text-blue-600">{activity.target}</span>
                  </p>
                  <p className="text-xs text-gray-500 mt-1">{activity.time}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900">我的任务</h3>
            <div className="flex items-center gap-2">
              <button className="p-1.5 text-gray-400 hover:text-gray-600 rounded hover:bg-gray-50">
                <Filter size={16} />
              </button>
              <button className="p-1.5 text-gray-400 hover:text-gray-600 rounded hover:bg-gray-50">
                <Calendar size={16} />
              </button>
            </div>
          </div>
          <div className="space-y-3">
            {myTasks.map((task) => (
              <div key={task.id} className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 transition-colors">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">{task.title}</p>
                    <div className="flex items-center gap-2 mt-2">
                      <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${getPriorityColor(task.priority)}`}>
                        {task.priority}
                      </span>
                      <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${getStatusColor(task.status)}`}>
                        {task.status}
                      </span>
                    </div>
                  </div>
                  <button className="p-1 text-gray-400 hover:text-gray-600">
                    <MoreHorizontal size={16} />
                  </button>
                </div>
                <div className="flex items-center gap-2 mt-3 text-xs text-gray-500">
                  <Clock size={14} />
                  <span>截止 {task.dueDate}</span>
                </div>
              </div>
            ))}
          </div>
          <button className="w-full mt-4 py-2.5 text-sm text-blue-600 hover:text-blue-700 font-medium border border-dashed border-blue-300 rounded-lg hover:border-blue-400 transition-colors">
            + 添加新任务
          </button>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
