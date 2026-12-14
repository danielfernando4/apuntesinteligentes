import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, AtSign, CheckCircle2, Mail, Save, School, User } from 'lucide-react';
import { apiRequest } from '@/api/client';
import {
  ACADEMIC_UNITS,
  errorMessage,
  extractFieldErrors,
  MODULE_API,
  statusOf,
  StudentProfile,
} from './types';

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const USERNAME_PATTERN = /^[A-Za-z0-9_]{3,30}$/;

export default function ProfilePage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [academicUnit, setAcademicUnit] = useState('secundaria');
  const [fullName, setFullName] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [messageKind, setMessageKind] = useState<'success' | 'error'>('success');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  const applyProfile = (profile: StudentProfile) => {
    setEmail(profile.email);
    setUsername(profile.username || '');
    setAcademicUnit(profile.academic_unit || 'secundaria');
    setFullName(profile.full_name || '');
  };

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      try {
        const profile = await apiRequest<StudentProfile>(`${MODULE_API}/perfil`);
        if (active) {
          applyProfile(profile);
        }
      } catch (error) {
        if (statusOf(error) === 401) {
          navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
          return;
        }
        if (active) {
          setMessageKind('error');
          setMessage(errorMessage(error, 'No se pudo cargar tu perfil'));
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, [navigate]);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmedEmail = email.trim().toLowerCase();
    const trimmedUsername = username.trim().toLowerCase();
    const trimmedUnit = academicUnit.trim().toLowerCase();
    const errors: Record<string, string> = {};
    if (!trimmedEmail || !EMAIL_PATTERN.test(trimmedEmail)) {
      errors.email = 'El correo no es válido';
    }
    if (!trimmedUsername || !USERNAME_PATTERN.test(trimmedUsername)) {
      errors.username = 'El nombre de usuario no es válido';
    }
    if (!trimmedUnit || !(ACADEMIC_UNITS as readonly string[]).includes(trimmedUnit)) {
      errors.academic_unit = 'La unidad académica no es válida';
    }
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      setMessageKind('error');
      setMessage(errors.email || errors.username || errors.academic_unit);
      return;
    }
    setFieldErrors({});
    setSaving(true);
    setMessage('');
    try {
      const updated = await apiRequest<StudentProfile>(`${MODULE_API}/perfil`, {
        method: 'PATCH',
        body: JSON.stringify({
          email: trimmedEmail,
          username: trimmedUsername,
          academic_unit: trimmedUnit,
          full_name: fullName.trim(),
        }),
      });
      applyProfile(updated);
      setMessageKind('success');
      setMessage('Perfil actualizado correctamente');
    } catch (error) {
      const status = statusOf(error);
      if (status === 401) {
        navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
        return;
      }
      const parsedFieldErrors = extractFieldErrors(error);
      setFieldErrors(parsedFieldErrors);
      setMessageKind('error');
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
        const firstFieldError = Object.values(parsedFieldErrors)[0];
        setMessage(firstFieldError || errorMessage(error, 'Los datos proporcionados no son válidos'));
      } else {
        setMessage(errorMessage(error, 'No se pudo actualizar el perfil'));
      }
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="max-w-2xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Mi perfil</h1>
        <p className="text-sm text-slate-500 mt-1">Mantén actualizados tus datos personales y tu correo de acceso.</p>
        {email ? (
          <p data-testid="perfil-correo-visible" className="text-sm font-medium text-indigo-600 mt-2">
            {email}
          </p>
        ) : null}
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div
          data-testid="perfil-mensaje"
          role={messageKind === 'error' ? 'alert' : 'status'}
          className="min-h-[1.25rem] text-sm mb-4"
        >
          {message ? (
            <span
              className={
                messageKind === 'error'
                  ? 'flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-red-700'
                  : 'flex items-start gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-emerald-700'
              }
            >
              {messageKind === 'error' ? (
                <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" aria-hidden="true" />
              ) : (
                <CheckCircle2 className="h-4 w-4 mt-0.5 shrink-0" aria-hidden="true" />
              )}
              <span>{message}</span>
            </span>
          ) : null}
        </div>

        {loading ? (
          <p data-testid="perfil-cargando" className="text-sm text-slate-500">
            Cargando perfil...
          </p>
        ) : (
          <form noValidate onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label htmlFor="perfil-full-name" className="block text-sm font-medium text-slate-700 mb-1">
                Nombre completo
              </label>
              <div className="relative">
                <User className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="perfil-full-name"
                  data-testid="profile-full-name"
                  name="full_name"
                  type="text"
                  autoComplete="name"
                  value={fullName}
                  onChange={(event) => setFullName(event.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              {fieldErrors.full_name ? <p className="text-xs text-red-600 mt-1">{fieldErrors.full_name}</p> : null}
            </div>

            <div>
              <label htmlFor="perfil-email" className="block text-sm font-medium text-slate-700 mb-1">
                Correo electrónico
              </label>
              <div className="relative">
                <Mail className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="perfil-email"
                  data-testid="profile-email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              {fieldErrors.email ? <p className="text-xs text-red-600 mt-1">{fieldErrors.email}</p> : null}
            </div>

            <div>
              <label htmlFor="perfil-username" className="block text-sm font-medium text-slate-700 mb-1">
                Nombre de usuario
              </label>
              <div className="relative">
                <AtSign className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="perfil-username"
                  data-testid="profile-username"
                  name="username"
                  type="text"
                  autoComplete="username"
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              {fieldErrors.username ? <p className="text-xs text-red-600 mt-1">{fieldErrors.username}</p> : null}
            </div>

            <div>
              <label htmlFor="perfil-academic-unit" className="block text-sm font-medium text-slate-700 mb-1">
                Unidad académica
              </label>
              <div className="relative">
                <School className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <select
                  id="perfil-academic-unit"
                  data-testid="profile-academic-unit"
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

            <button
              type="submit"
              data-testid="perfil-guardar"
              disabled={saving}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <Save className="h-4 w-4" aria-hidden="true" />
              {saving ? 'Guardando cambios...' : 'Guardar cambios'}
            </button>
          </form>
        )}
      </div>
    </section>
  );
}
