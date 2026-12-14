import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, AtSign, GraduationCap, LockKeyhole, Mail, School, User } from 'lucide-react';
import { useAuth } from './AuthContext';
import { ACADEMIC_UNITS, errorMessage, extractFieldErrors, statusOf } from './types';

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const USERNAME_PATTERN = /^[A-Za-z0-9_]{3,30}$/;

export default function RegisterPage() {
  const navigate = useNavigate();
  const { register } = useAuth();

  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [academicUnit, setAcademicUnit] = useState('secundaria');
  const [fullName, setFullName] = useState('');
  const [message, setMessage] = useState('');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmedEmail = email.trim().toLowerCase();
    const trimmedUsername = username.trim().toLowerCase();
    const trimmedUnit = academicUnit.trim().toLowerCase();
    const errors: Record<string, string> = {};
    if (!trimmedEmail || !EMAIL_PATTERN.test(trimmedEmail)) {
      errors.email = 'El correo no es válido';
    }
    if (!trimmedUsername) {
      errors.username = 'El nombre de usuario no es válido';
    } else if (!USERNAME_PATTERN.test(trimmedUsername)) {
      errors.username = 'El nombre de usuario no es válido';
    }
    if (!password.trim()) {
      errors.password = 'La contraseña es obligatoria';
    } else if (password.length < 8) {
      errors.password = 'La contraseña debe tener al menos 8 caracteres';
    }
    if (!trimmedUnit || !(ACADEMIC_UNITS as readonly string[]).includes(trimmedUnit)) {
      errors.academic_unit = 'La unidad académica no es válida';
    }
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      setMessage(errors.email || errors.username || errors.password || errors.academic_unit);
      return;
    }
    setFieldErrors({});
    setSubmitting(true);
    setMessage('');
    try {
      await register(trimmedEmail, trimmedUsername, password, trimmedUnit, fullName);
      navigate('/login', {
        replace: true,
        state: { message: 'Cuenta creada correctamente. Inicia sesión para continuar.' },
      });
    } catch (error) {
      const status = statusOf(error);
      const parsedFieldErrors = extractFieldErrors(error);
      setFieldErrors(parsedFieldErrors);
      if (status === 409) {
        const detail = errorMessage(error, '');
        if (detail.toLowerCase().includes('nombre de usuario')) {
          setMessage('El nombre de usuario ya está en uso');
        } else if (detail.toLowerCase().includes('correo')) {
          setMessage('El correo ya está en uso');
        } else {
          setMessage('El correo o el nombre de usuario ya están en uso');
        }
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
            data-testid="register-error"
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
                  data-testid="register-email"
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
              <label htmlFor="registro-username" className="block text-sm font-medium text-slate-700 mb-1">
                Nombre de usuario
              </label>
              <div className="relative">
                <AtSign className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="registro-username"
                  data-testid="register-username"
                  name="username"
                  type="text"
                  autoComplete="username"
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  placeholder="estudiante_uno"
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              <p className="text-xs text-slate-400 mt-1">Entre 3 y 30 caracteres: letras, números o guion bajo.</p>
              {fieldErrors.username ? <p className="text-xs text-red-600 mt-1">{fieldErrors.username}</p> : null}
            </div>

            <div>
              <label htmlFor="registro-password" className="block text-sm font-medium text-slate-700 mb-1">
                Contraseña
              </label>
              <div className="relative">
                <LockKeyhole className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="registro-password"
                  data-testid="register-password"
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
              <label htmlFor="registro-academic-unit" className="block text-sm font-medium text-slate-700 mb-1">
                Unidad académica
              </label>
              <div className="relative">
                <School className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <select
                  id="registro-academic-unit"
                  data-testid="register-academic-unit"
                  name="academic_unit"
                  value={academicUnit}
                  onChange={(event) => setAcademicUnit(event.target.value)}
                  className="w-full appearance-none rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                >
                  <option value="primaria">Primaria</option>
                  <option value="secundaria">Secundaria</option>
                  <option value="universidad">Universidad</option>
                </select>
              </div>
              {fieldErrors.academic_unit ? (
                <p className="text-xs text-red-600 mt-1">{fieldErrors.academic_unit}</p>
              ) : null}
            </div>

            <div>
              <label htmlFor="registro-nombre" className="block text-sm font-medium text-slate-700 mb-1">
                Nombre completo
              </label>
              <div className="relative">
                <User className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="registro-nombre"
                  data-testid="register-full-name"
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
              data-testid="register-submit"
              disabled={submitting}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {submitting ? 'Creando cuenta...' : 'Registrarse'}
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
