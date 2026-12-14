import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle2, FileText, Languages, Moon, Save, Sun } from 'lucide-react';
import { apiRequest } from '@/api/client';
import { errorMessage, MODULE_API, Preferences, statusOf } from './types';

export default function PreferencesPage() {
  const navigate = useNavigate();
  const [theme, setTheme] = useState('claro');
  const [language, setLanguage] = useState('es');
  const [noteFormat, setNoteFormat] = useState('markdown');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [messageKind, setMessageKind] = useState<'success' | 'error'>('success');

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      try {
        const prefs = await apiRequest<Preferences>(`${MODULE_API}/preferencias`);
        if (active) {
          setTheme(prefs.theme);
          setLanguage(prefs.language);
          setNoteFormat(prefs.note_format);
        }
      } catch (error) {
        if (statusOf(error) === 401) {
          navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
          return;
        }
        if (active) {
          setMessageKind('error');
          setMessage(errorMessage(error, 'No se pudieron cargar tus preferencias'));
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
    setSaving(true);
    setMessage('');
    try {
      const updated = await apiRequest<Preferences>(`${MODULE_API}/preferencias`, {
        method: 'PATCH',
        body: JSON.stringify({ theme, language, note_format: noteFormat }),
      });
      setTheme(updated.theme);
      setLanguage(updated.language);
      setNoteFormat(updated.note_format);
      window.dispatchEvent(new CustomEvent('kosmo:theme-updated', { detail: updated.theme }));
      setMessageKind('success');
      setMessage('Preferencias guardadas correctamente');
    } catch (error) {
      const status = statusOf(error);
      if (status === 401) {
        navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
        return;
      }
      setMessageKind('error');
      if (status === 422) {
        setMessage(errorMessage(error, 'El valor no es válido'));
      } else {
        setMessage(errorMessage(error, 'No se pudieron guardar las preferencias'));
      }
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="max-w-2xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Preferencias</h1>
        <p className="text-sm text-slate-500 mt-1">Ajusta cómo se muestran y guardan tus apuntes en tu espacio personal.</p>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div
          data-testid="pref-mensaje"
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
          <p data-testid="pref-cargando" className="text-sm text-slate-500">
            Cargando preferencias...
          </p>
        ) : (
          <form noValidate data-testid="preferencias-formulario" onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label htmlFor="pref-tema" className="block text-sm font-medium text-slate-700 mb-1">
                Tema visual
              </label>
              <div className="relative">
                {theme === 'oscuro' ? (
                  <Moon className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                ) : (
                  <Sun className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                )}
                <select
                  id="pref-tema"
                  data-testid="preferences-theme"
                  name="theme"
                  value={theme}
                  onChange={(event) => setTheme(event.target.value)}
                  className="w-full appearance-none rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                >
                  <option value="claro">Claro</option>
                  <option value="oscuro">Oscuro</option>
                </select>
              </div>
            </div>

            <div>
              <label htmlFor="pref-idioma" className="block text-sm font-medium text-slate-700 mb-1">
                Idioma
              </label>
              <div className="relative">
                <Languages className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <select
                  id="pref-idioma"
                  data-testid="pref-idioma"
                  name="language"
                  value={language}
                  onChange={(event) => setLanguage(event.target.value)}
                  className="w-full appearance-none rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                >
                  <option value="es">Español</option>
                  <option value="en">Inglés</option>
                </select>
              </div>
            </div>

            <div>
              <label htmlFor="pref-formato" className="block text-sm font-medium text-slate-700 mb-1">
                Formato de las notas
              </label>
              <div className="relative">
                <FileText className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <select
                  id="pref-formato"
                  data-testid="pref-formato"
                  name="note_format"
                  value={noteFormat}
                  onChange={(event) => setNoteFormat(event.target.value)}
                  className="w-full appearance-none rounded-lg border border-slate-300 bg-white pl-9 pr-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                >
                  <option value="markdown">Markdown</option>
                  <option value="texto">Texto plano</option>
                </select>
              </div>
            </div>

            <button
              type="submit"
              data-testid="pref-guardar"
              disabled={saving}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <Save className="h-4 w-4" aria-hidden="true" />
              {saving ? 'Guardando preferencias...' : 'Guardar preferencias'}
            </button>
          </form>
        )}
      </div>
    </section>
  );
}
