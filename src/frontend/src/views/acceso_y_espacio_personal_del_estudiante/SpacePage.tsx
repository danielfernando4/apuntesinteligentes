import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, BookOpen, CheckCircle2, FileText, FolderTree, Languages, Moon, Sun } from 'lucide-react';
import { apiRequest } from '@/api/client';
import { errorMessage, MODULE_API, SpaceSummary, statusOf, StudentProfile } from './types';

export default function SpacePage() {
  const navigate = useNavigate();
  const [space, setSpace] = useState<SpaceSummary | null>(null);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [profileNote, setProfileNote] = useState('');

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      setError('');
      try {
        const summary = await apiRequest<SpaceSummary>(`${MODULE_API}/espacio`);
        if (active) {
          setSpace(summary);
        }
      } catch (err) {
        if (statusOf(err) === 401) {
          navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
          return;
        }
        if (active) {
          setError(errorMessage(err, 'No se pudo cargar tu espacio personal'));
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
      try {
        const profileData = await apiRequest<StudentProfile>(`${MODULE_API}/perfil`);
        if (active) {
          setProfile(profileData);
        }
      } catch (err) {
        if (statusOf(err) === 401) {
          navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
          return;
        }
        if (active) {
          setProfileNote('No se pudieron actualizar los datos del perfil.');
        }
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, [navigate]);

  const totalItems = space
    ? (space.materias ?? 0) + (space.subdivisiones ?? 0) + (space.apuntes ?? 0)
    : 0;

  return (
    <section data-testid="space-shell">
      <div data-testid="space-header" className="mb-6">
        <h1 data-testid="espacio-personal-titulo" className="text-2xl font-bold text-slate-900">
          Mi espacio personal
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Consulta tus datos y preferencias. Todo lo que crees quedará asociado únicamente a tu cuenta.
        </p>
      </div>

      {loading ? (
        <div data-testid="espacio-cargando" className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Cargando tu espacio personal...
        </div>
      ) : error ? (
        <div role="alert" className="flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : space ? (
        <div data-testid="espacio-panel" className="grid gap-6">
          {profileNote ? (
            <p className="flex items-center gap-2 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800">
              <AlertCircle className="h-4 w-4" aria-hidden="true" />
              {profileNote}
            </p>
          ) : null}

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">Cuenta de estudiante</p>
                <h2 className="mt-1 text-xl font-semibold text-slate-900">
                  {profile?.full_name || space.full_name || 'Estudiante'}
                </h2>
                <p className="text-sm text-slate-600 mt-1">{profile?.email || space.email}</p>
                <p className="text-xs text-slate-400 mt-1">Identificador: {space.student_id}</p>
              </div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700 border border-emerald-200">
                <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
                Espacio privado activo
              </span>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center gap-2 text-slate-500 text-sm">
                <BookOpen className="h-4 w-4" aria-hidden="true" />
                Materias
              </div>
              <p className="mt-2 text-2xl font-bold text-slate-900">{space.materias ?? 0}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center gap-2 text-slate-500 text-sm">
                <FolderTree className="h-4 w-4" aria-hidden="true" />
                Subdivisiones
              </div>
              <p className="mt-2 text-2xl font-bold text-slate-900">{space.subdivisiones ?? 0}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center gap-2 text-slate-500 text-sm">
                <FileText className="h-4 w-4" aria-hidden="true" />
                Apuntes
              </div>
              <p className="mt-2 text-2xl font-bold text-slate-900">{space.apuntes ?? 0}</p>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-sm font-semibold text-slate-800 mb-4">Preferencias vigentes</h2>
            <div className="flex flex-wrap gap-3 text-sm">
              <span className="inline-flex items-center gap-2 rounded-full bg-slate-100 px-3 py-1.5 text-slate-700">
                {space.preferences.theme === 'oscuro' ? (
                  <Moon className="h-4 w-4" aria-hidden="true" />
                ) : (
                  <Sun className="h-4 w-4" aria-hidden="true" />
                )}
                Tema: {space.preferences.theme}
              </span>
              <span className="inline-flex items-center gap-2 rounded-full bg-slate-100 px-3 py-1.5 text-slate-700">
                <Languages className="h-4 w-4" aria-hidden="true" />
                Idioma: {space.preferences.language}
              </span>
              <span className="inline-flex items-center gap-2 rounded-full bg-slate-100 px-3 py-1.5 text-slate-700">
                <FileText className="h-4 w-4" aria-hidden="true" />
                Formato: {space.preferences.note_format}
              </span>
            </div>
          </div>

          {totalItems === 0 ? (
            <div
              data-testid="espacio-vacio"
              className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center"
            >
              <BookOpen className="mx-auto h-8 w-8 text-indigo-400" aria-hidden="true" />
              <h3 className="mt-3 text-base font-semibold text-slate-800">Tu espacio todavía está vacío</h3>
              <p className="mt-1 text-sm text-slate-500">
                Cuando crees materias, subdivisiones y apuntes aparecerán aquí, siempre visibles solo para ti.
              </p>
            </div>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}
