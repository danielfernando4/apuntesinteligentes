import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Mail, Save, User } from 'lucide-react';
import { apiRequest } from '@/api/client';
import { errorMessage, extractFieldErrors, MODULE_API, statusOf, StudentProfile } from './types';

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function splitName(fullName: string): { nombre: string; apellidos: string } {
  const trimmed = (fullName || '').trim();
  if (!trimmed) {
    return { nombre: '', apellidos: '' };
  }
  const index = trimmed.indexOf(' ');
  if (index === -1) {
    return { nombre: trimmed, apellidos: '' };
  }
  return { nombre: trimmed.slice(0, index), apellidos: trimmed.slice(index + 1).trim() };
}

export default function ProfilePage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [nombre, setNombre] = useState('');
  const [apellidos, setApellidos] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [messageKind, setMessageKind] = useState<'success' | 'error'>('success');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  const applyProfile = (profile: StudentProfile) => {
    setEmail(profile.email);
    const parts = splitName(profile.full_name);
    setNombre(parts.nombre);
    setApellidos(parts.apellidos);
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
    const trimmedEmail = email.trim();
    if (!trimmedEmail || !EMAIL_PATTERN.test(trimmedEmail)) {
      setFieldErrors({ email: 'El correo no es válido' });
      setMessageKind('error');
      setMessage('El correo no es válido');
      return;
    }
    const fullName = [nombre.trim(), apellidos.trim()].filter(Boolean).join(' ');
    setFieldErrors({});
    setSaving(true);
    setMessage('');
    try {
      const updated = await apiRequest<StudentProfile>(`${MODULE_API}/perfil`, {
        method: 'PATCH',
        body: JSON.stringify({ email: trimmedEmail, full_name: fullName }),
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
      setFieldErrors(extractFieldErrors(error));
      setMessageKind('error');
      if (status === 409) {
        setMessage('El correo ya está en uso');
      } else if (status === 422) {
        setMessage(errorMessage(error, 'El correo no es válido'));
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
            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label htmlFor="perfil-nombre" className="block text-sm font-medium text-slate-700 mb-1">
                  Nombre
                </label>
                <div className="relative">
                  <User className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                  <input
                    id="perfil-nombre"
                    data-testid="perfil-nombre"
                    name="nombre"
                    type="text"
                    autoComplete="given-name"
                    value={nombre}
                    onChange={(event) => setNombre(event.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                  />
                </div>
                {fieldErrors.full_name || fieldErrors.nombre ? (
                  <p className="text-xs text-red-600 mt-1">{fieldErrors.full_name || fieldErrors.nombre}</p>
                ) : null}
              </div>

              <div>
                <label htmlFor="perfil-apellidos" className="block text-sm font-medium text-slate-700 mb-1">
                  Apellidos
                </label>
                <input
                  id="perfil-apellidos"
                  data-testid="perfil-apellidos"
                  name="apellidos"
                  type="text"
                  autoComplete="family-name"
                  value={apellidos}
                  onChange={(event) => setApellidos(event.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
            </div>

            <div>
              <label htmlFor="perfil-email" className="block text-sm font-medium text-slate-700 mb-1">
                Correo electrónico
              </label>
              <div className="relative">
                <Mail className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <input
                  id="perfil-email"
                  data-testid="perfil-email"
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
