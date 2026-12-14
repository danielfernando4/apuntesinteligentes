import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { AlertCircle, AtSign, CheckCircle2, GraduationCap, LockKeyhole } from 'lucide-react';
import { useAuth } from './AuthContext';
import { errorMessage, extractFieldErrors, statusOf } from './types';

interface LocationState {
  message?: string;
}

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();
  const locationMessage = (location.state as LocationState | null)?.message;

  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState(locationMessage || '');
  const [messageKind, setMessageKind] = useState<'info' | 'error' | 'success'>(locationMessage ? 'info' : 'success');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const errors: Record<string, string> = {};
    const trimmedIdentifier = identifier.trim();
    if (!trimmedIdentifier || !password.trim()) {
      setMessage('El identificador y la contraseña son obligatorios');
      setMessageKind('error');
      setFieldErrors(errors);
      return;
    }
    setFieldErrors({});
    setSubmitting(true);
    setMessage('');
    try {
      await login(trimmedIdentifier, password);
      navigate('/espacio-personal', { replace: true });
    } catch (error) {
      const status = statusOf(error);
      const parsed = extractFieldErrors(error);
      setFieldErrors(parsed);
      if (status === 401) {
        setMessage('Credenciales no válidas');
      } else if (status === 422) {
        setMessage(errorMessage(error, 'El identificador y la contraseña son obligatorios'));
      } else {
        setMessage(errorMessage(error, 'No se pudo iniciar sesión'));
      }
      setMessageKind('error');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-indigo-950 to-slate-900 flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md">
        <div className="flex items-center justify-center gap-2 mb-6 text-white">
          <GraduationCap className="h-8 w-8 text-indigo-300" aria-hidden="true" />
          <span className="text-xl font-semibold tracking-tight">ApuntesInteligentes</span>
        </div>
        <div className="bg-white rounded-2xl shadow-2xl border border-slate-200/70 p-8">
          <div className="mb-6">
            <h1 className="text-2xl font-bold text-slate-900">Iniciar sesión</h1>
            <p className="text-sm text-slate-500 mt-1">Accede a tu espacio personal de apuntes académicos.</p>
          </div>

          <div
            data-testid="login-error"
            role={messageKind === 'error' ? 'alert' : 'status'}
            className="min-h-[1.25rem] text-sm mb-4"
          >
            {message ? (
              <span
                className={
                  messageKind === 'error'
                    ? 'flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-red-700'
                    : messageKind === 'info'
                      ? 'flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-amber-800'
                      : 'flex items-start gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-emerald-700'
                }
              >
                {messageKind === 'error' ? (
                  <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" aria-hidden="true" />
                ) : (
                  <CheckCircle2 className="h-4 w-4 mt-0.5 shrink-0" aria-hidden="true" />
                )}
                <span data-testid="auth-required-message">{message}</span>
              </span>
            ) : null}
          </div>

          <form noValidate data-testid="login-form" onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label htmlFor="login-identifier" className="block text-sm font-medium text-slate-700 mb-1">
                Correo o nombre de usuario
              </label>
              <div className="relative">
                <AtSign className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="login-identifier"
                  data-testid="login-identifier"
                  name="identifier"
                  type="text"
                  autoComplete="username"
                  value={identifier}
                  onChange={(event) => setIdentifier(event.target.value)}
                  placeholder="tu.correo@example.com o tu_usuario"
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              {fieldErrors.identifier || fieldErrors.email ? (
                <p className="text-xs text-red-600 mt-1">{fieldErrors.identifier || fieldErrors.email}</p>
              ) : null}
            </div>

            <div>
              <label htmlFor="login-password" className="block text-sm font-medium text-slate-700 mb-1">
                Contraseña
              </label>
              <div className="relative">
                <LockKeyhole className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="login-password"
                  data-testid="login-password"
                  name="password"
                  type="password"
                  autoComplete="current-password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Tu contraseña"
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              {fieldErrors.password ? <p className="text-xs text-red-600 mt-1">{fieldErrors.password}</p> : null}
            </div>

            <button
              type="submit"
              data-testid="login-submit"
              disabled={submitting}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {submitting ? 'Iniciando sesión...' : 'Iniciar sesión'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-500">
            ¿No tienes cuenta?{' '}
            <Link to="/registro" className="font-medium text-indigo-600 hover:text-indigo-700">
              Crear cuenta
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
