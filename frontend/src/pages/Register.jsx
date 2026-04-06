import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Eye, EyeOff, Loader2, Check, X, Sparkles, Shield, Zap } from 'lucide-react';
import api from '../api';

export default function Register() {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: ''
  });
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const passwordRequirements = [
    { label: '至少8个字符', test: (p) => p.length >= 8 },
    { label: '包含数字', test: (p) => /\d/.test(p) },
    { label: '包含大写字母', test: (p) => /[A-Z]/.test(p) },
    { label: '包含小写字母', test: (p) => /[a-z]/.test(p) },
  ];

  const requirementsMet = passwordRequirements.map(req => req.test(formData.password));

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (formData.password !== formData.confirmPassword) {
      setError('两次输入的密码不一致');
      return;
    }

    if (!requirementsMet.every(Boolean)) {
      setError('请满足所有密码要求');
      return;
    }

    setLoading(true);

    try {
      await api.post('/auth/register', {
        username: formData.username,
        email: formData.email,
        password: formData.password
      });
      await login(formData.username, formData.password);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.error || '注册失败，请稍后重试');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex">
      {/* Left Panel - Form */}
      <div className="flex-1 flex items-center justify-center p-8 bg-surface-50 dark:bg-surface-900">
        <div className="w-full max-w-md">
          {/* Mobile Logo */}
          <div className="lg:hidden text-center mb-8">
            <div className="w-16 h-16 bg-gradient-to-br from-primary-500 via-purple-500 to-accent-500 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg shadow-primary-500/30">
              <span className="text-white font-bold text-2xl">TC</span>
            </div>
            <h1 className="text-2xl font-bold gradient-text">TestCase Platform</h1>
          </div>

          {/* Form Card */}
          <div className="relative">
            <div className="absolute inset-0 bg-gradient-to-r from-accent-500 to-primary-500 rounded-3xl blur-xl opacity-20" />
            <div className="relative bg-white/80 dark:bg-slate-800/80 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/50 dark:border-slate-700/50 p-8 animate-fade-in-up">
              <div className="text-center mb-8">
                <div className="w-16 h-16 bg-gradient-to-br from-accent-500 via-purple-500 to-primary-500 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg shadow-accent-500/30">
                  <Sparkles size={32} className="text-white" />
                </div>
                <h2 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">创建账号</h2>
                <p className="text-slate-500 dark:text-slate-400">加入我们，开始高效测试管理</p>
              </div>

              {error && (
                <div className="mb-6 p-4 bg-danger-50 dark:bg-danger-900/20 border border-danger-200 dark:border-danger-800 rounded-2xl animate-fade-in">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 bg-danger-100 dark:bg-danger-900/30 rounded-lg flex items-center justify-center flex-shrink-0">
                      <X size={18} className="text-danger-600" />
                    </div>
                    <p className="text-sm text-danger-600 dark:text-danger-400">{error}</p>
                  </div>
                </div>
              )}

              <form onSubmit={handleSubmit} className="space-y-5">
                <div>
                  <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                    用户名
                  </label>
                  <input
                    type="text"
                    name="username"
                    value={formData.username}
                    onChange={handleChange}
                    className="w-full px-4 py-3.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all input-glow"
                    placeholder="设置用户名"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                    邮箱
                  </label>
                  <input
                    type="email"
                    name="email"
                    value={formData.email}
                    onChange={handleChange}
                    className="w-full px-4 py-3.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all input-glow"
                    placeholder="输入邮箱地址"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                    密码
                  </label>
                  <div className="relative">
                    <input
                      type={showPassword ? 'text' : 'password'}
                      name="password"
                      value={formData.password}
                      onChange={handleChange}
                      className="w-full px-4 py-3.5 pr-12 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all input-glow"
                      placeholder="设置密码"
                      required
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-4 top-1/2 -translate-y-1/2 w-8 h-8 flex items-center justify-center text-slate-400 hover:text-slate-600 dark:hover:text-slate-300 transition-colors"
                    >
                      {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>

                  {formData.password && (
                    <div className="mt-3 space-y-2">
                      {passwordRequirements.map((req, index) => (
                        <div key={index} className="flex items-center gap-2 text-xs">
                          <div className={`w-4 h-4 rounded-full flex items-center justify-center transition-colors ${requirementsMet[index] ? 'bg-success-500' : 'bg-slate-200 dark:bg-slate-700'}`}>
                            {requirementsMet[index] ? (
                              <Check size={12} className="text-white" />
                            ) : (
                              <div className="w-2 h-2 bg-white dark:bg-slate-600 rounded-full" />
                            )}
                          </div>
                          <span className={requirementsMet[index] ? 'text-success-600 dark:text-success-400' : 'text-slate-500 dark:text-slate-400'}>
                            {req.label}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                    确认密码
                  </label>
                  <input
                    type="password"
                    name="confirmPassword"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    className="w-full px-4 py-3.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all input-glow"
                    placeholder="再次输入密码"
                    required
                  />
                  {formData.confirmPassword && formData.password !== formData.confirmPassword && (
                    <p className="mt-2 text-xs text-danger-600 dark:text-danger-400 flex items-center gap-1">
                      <X size={12} />
                      两次输入的密码不一致
                    </p>
                  )}
                </div>

                <div className="flex items-start gap-3 p-4 bg-surface-50 dark:bg-slate-900/50 rounded-xl">
                  <input
                    type="checkbox"
                    required
                    className="mt-1 w-4 h-4 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                  />
                  <p className="text-xs text-slate-600 dark:text-slate-400">
                    我已阅读并同意
                    <a href="#" className="text-primary-600 dark:text-primary-400 hover:underline mx-1">服务条款</a>
                    和
                    <a href="#" className="text-primary-600 dark:text-primary-400 hover:underline mx-1">隐私政策</a>
                  </p>
                </div>

                <button
                  type="submit"
                  disabled={loading || !requirementsMet.every(Boolean)}
                  className="w-full py-3.5 bg-gradient-to-r from-accent-500 via-purple-500 to-primary-500 hover:from-accent-600 hover:via-purple-600 hover:to-primary-600 text-white font-bold rounded-xl transition-all duration-300 shadow-lg shadow-accent-500/30 hover:shadow-xl hover:shadow-accent-500/40 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 btn-glow"
                >
                  {loading ? (
                    <>
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      <span>注册中...</span>
                    </>
                  ) : (
                    <>
                      <Sparkles size={20} />
                      <span>创建账号</span>
                    </>
                  )}
                </button>
              </form>

              <div className="mt-8 text-center">
                <p className="text-slate-500 dark:text-slate-400">
                  已有账号？{' '}
                  <Link to="/login" className="text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 font-semibold transition-colors">
                    立即登录
                  </Link>
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Right Panel - Branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-accent-600 via-purple-600 to-primary-600 relative overflow-hidden">
        <div className="absolute inset-0">
          <div className="absolute top-0 right-0 w-96 h-96 bg-white/10 rounded-full blur-3xl animate-pulse-soft" />
          <div className="absolute bottom-0 left-0 w-96 h-96 bg-primary-400/20 rounded-full blur-3xl animate-pulse-soft" style={{ animationDelay: '1s' }} />
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-128 h-128 bg-accent-400/20 rounded-full blur-3xl animate-pulse-soft" style={{ animationDelay: '2s' }} />
        </div>

        <div className="relative z-10 flex flex-col justify-center px-16 text-white">
          <div className="mb-12">
            <div className="w-20 h-20 bg-white/20 backdrop-blur-sm rounded-3xl flex items-center justify-center mb-6 shadow-2xl">
              <span className="text-4xl font-bold">TC</span>
            </div>
            <h1 className="text-5xl font-bold mb-4">开启测试管理新篇章</h1>
            <p className="text-xl text-white/80">专业的测试用例管理解决方案</p>
          </div>

          <div className="space-y-6">
            <div className="flex items-start gap-4 p-4 bg-white/10 backdrop-blur-sm rounded-2xl">
              <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center flex-shrink-0">
                <Zap size={24} />
              </div>
              <div>
                <h3 className="font-bold text-lg mb-1">快速上手</h3>
                <p className="text-white/70 text-sm">简洁直观的界面，5分钟即可熟练使用</p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 bg-white/10 backdrop-blur-sm rounded-2xl">
              <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center flex-shrink-0">
                <Shield size={24} />
              </div>
              <div>
                <h3 className="font-bold text-lg mb-1">数据安全</h3>
                <p className="text-white/70 text-sm">企业级数据加密保护您的测试资产</p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 bg-white/10 backdrop-blur-sm rounded-2xl">
              <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center flex-shrink-0">
                <Sparkles size={24} />
              </div>
              <div>
                <h3 className="font-bold text-lg mb-1">持续创新</h3>
                <p className="text-white/70 text-sm">定期更新迭代，始终保持领先</p>
              </div>
            </div>
          </div>
        </div>

        <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-black/20 to-transparent" />
      </div>
    </div>
  );
}
