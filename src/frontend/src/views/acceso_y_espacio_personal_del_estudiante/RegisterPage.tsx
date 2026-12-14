import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, GraduationCap, LockKeyhole, Mail, User } from 'lucide-react';
import { useAuth } from './AuthContext';
import { errorMessage, extractFieldErrors, statusOf } from './types';

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function RegisterPage() {
  const navigate = useNavigate();
  const { register } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [message, setMessage] = useState('');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmedEmail = email.trim();
    const errors: Record<string, string> = {};
    if (!trimmedEmail) {
      errors.email = 'El correo no es válido';
    } else if (!EMAIL_PATTERN.test(trimmedEmail)) {
      errors.email = 'El correo no es válido';
    }
    if (!password.trim()) {
      errors.password = 'La contraseña es obligatoria';
    } else if (password.length < 8) {
      errors.password = 'La contraseña debe tener al menos 8 caracteres';
    }
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      setMessage(errors.email || errors.password);
      return;
    }
    setFieldErrors({});
    setSubmitting(true);
    setMessage('');
    try {
      await register(trimmedEmail, password, fullName);
      navigate('/espacio-personal', { replace: true });
    } catch (error) {
      const status = statusOf(error);
      setFieldErrors(extractFieldErrors(error));
      if (status === 409) {
        setMessage('El correo ya está en uso');
      } else if (status === 422) {
        setMessage(errorMessage(error, 'Los datos proporcionados no son válidos'));
      } else {
        setMessage(errorMessage(error, 'No se pudo crear la cuenta'));
      }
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
            <h1 className="text-2xl font-bold text-slate-900">Crear cuenta de estudiante</h1>
            <p className="text-sm text-slate-500 mt-1">Tu espacio privado para organizar materias y apuntes.</p>
          </div>

          <div
            data-testid="registro-mensaje"
            role={message ? 'alert' : 'status'}
            className="min-h-[1.25rem] text-sm mb-4"
          >
            {message ? (
              <span className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-red-700">
                <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" aria-hidden="true" />
                <span>{message}</span>
              </span>
            ) : null}
          </div>

          <form noValidate onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label htmlFor="registro-email" className="block text-sm font-medium text-slate-700 mb-1">
                Correo electrónico
              </label>
              <div className="relative">
                <Mail className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="registro-email"
                  data-testid="registro-email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  placeholder="tu.correo@example.com"
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              {fieldErrors.email ? <p className="text-xs text-red-600 mt-1">{fieldErrors.email}</p> : null}
            </div>

            <div>
              <label htmlFor="registro-password" className="block text-sm font-medium text-slate-700 mb-1">
                Contraseña
              </label>
              <div className="relative">
                <LockKeyhole className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="registro-password"
                  data-testid="registro-password"
                  name="password"
                  type="password"
                  autoComplete="new-password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Mínimo 8 caracteres"
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              {fieldErrors.password ? <p className="text-xs text-red-600 mt-1">{fieldErrors.password}</p> : null}
            </div>

            <div>
              <label htmlFor="registro-nombre" className="block text-sm font-medium text-slate-700 mb-1">
                Nombre completo
              </label>
              <div className="relative">
                <User className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="registro-nombre"
                  data-testid="registro-nombre"
                  name="full_name"
                  type="text"
                  autoComplete="name"
                  value={fullName}
                  onChange={(event) => setFullName(event.target.value)}
                  placeholder="Opcional"
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
            </div>

            <button
              type="submit"
              data-testid="registro-submit"
              disabled={submitting}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {submitting ? 'Creando cuenta...' : 'Crear cuenta'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-500">
            ¿Ya tienes cuenta?{' '}
            <Link to="/login" className="font-medium text-indigo-600 hover:text-indigo-700">
              Iniciar sesión
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
