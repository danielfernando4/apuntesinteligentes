import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { AlertCircle, BookOpen, Save, X } from 'lucide-react';
import { extractFieldErrors, errorMessage, statusOf } from '../acceso_y_espacio_personal_del_estudiante/types';
import {
  createNote,
  flattenSubdivisions,
  getNote,
  listSubjects,
  listSubdivisions,
  SubjectOption,
  updateNote,
} from './api';

export default function NoteFormPage() {
  const { apunteId, materiaId } = useParams<{ apunteId?: string; materiaId?: string }>();
  const isEditing = Boolean(apunteId);
  const navigate = useNavigate();

  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [subjectId, setSubjectId] = useState('');
  const [subdivisionId, setSubdivisionId] = useState('');
  const [subjects, setSubjects] = useState<SubjectOption[]>([]);
  const [subdivisions, setSubdivisions] = useState<Array<{ id: string; label: string }>>([]);
  const [loading, setLoading] = useState(true);
  const [loadingSubdivisions, setLoadingSubdivisions] = useState(false);
  const [saving, setSaving] = useState(false);
  const [generalError, setGeneralError] = useState('');
  const [permissionError, setPermissionError] = useState('');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [authRequired, setAuthRequired] = useState(false);

  const handleAuth = useCallback(
    (err: unknown) => {
      if (statusOf(err) === 401) {
        setAuthRequired(true);
        navigate('/login', {
          replace: true,
          state: { message: 'Debes iniciar sesión nuevamente' },
        });
        return true;
      }
      return false;
    },
    [navigate],
  );

  const loadSubdivisions = useCallback(async (selectedSubjectId: string) => {
    if (!selectedSubjectId) {
      setSubdivisions([]);
      return;
    }
    setLoadingSubdivisions(true);
    try {
      const data = await listSubdivisions(selectedSubjectId);
      const flat = flattenSubdivisions(data || []).map(({ node, depth }) => ({
        id: node.id,
        label: `${'— '.repeat(depth)}${node.nombre}`,
      }));
      setSubdivisions(flat);
    } catch {
      setSubdivisions([]);
    } finally {
      setLoadingSubdivisions(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    const bootstrap = async () => {
      setLoading(true);
      setGeneralError('');
      setPermissionError('');
      setFieldErrors({});
      setTitle('');
      setContent('');
      setSubjectId('');
      setSubdivisionId('');
      setSubdivisions([]);
      try {
        const subjectList = await listSubjects();
        if (!active) {
          return;
        }
        setSubjects(subjectList || []);
        if (isEditing && apunteId) {
          const note = await getNote(apunteId);
          if (!active) {
            return;
          }
          setTitle(note.titulo);
          setContent(note.contenido);
          const noteSubject = note.materia_id || note.subject_id || '';
          const noteSubdivision = note.subdivision_id || '';
          setSubjectId(noteSubject);
          setSubdivisionId(noteSubdivision);
          if (noteSubject) {
            await loadSubdivisions(noteSubject);
          }
        } else if (materiaId) {
          setSubjectId(materiaId);
          await loadSubdivisions(materiaId);
        }
      } catch (err) {
        if (!active) {
          return;
        }
        if (handleAuth(err)) {
          return;
        }
        if (statusOf(err) === 403) {
          setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
        } else if (statusOf(err) === 404) {
          setGeneralError(errorMessage(err, 'El apunte no existe'));
        } else {
          setGeneralError(errorMessage(err, 'No se pudo cargar el apunte'));
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };
    void bootstrap();
    return () => {
      active = false;
    };
  }, [apunteId, isEditing, materiaId, handleAuth, loadSubdivisions]);

  const handleSubjectChange = async (value: string) => {
    setSubjectId(value);
    setSubdivisionId('');
    setFieldErrors((prev) => ({ ...prev, materia_id: '', subdivision_id: '' }));
    await loadSubdivisions(value);
  };

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const errors: Record<string, string> = {};
    if (!title.trim()) {
      errors.titulo = 'El título del apunte es obligatorio';
    }
    if (!content.trim()) {
      errors.contenido = 'El contenido del apunte es obligatorio';
    }
    if (!isEditing) {
      if (!subjectId) {
        errors.materia_id = 'La materia es obligatoria';
      }
      if (!subdivisionId) {
        errors.subdivision_id = 'La subdivisión es obligatoria';
      }
    }
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) {
      setGeneralError(Object.values(errors)[0]);
      return;
    }
    setSaving(true);
    setGeneralError('');
    setPermissionError('');
    try {
      if (isEditing && apunteId) {
        await updateNote(apunteId, {
          titulo: title.trim(),
          contenido: content.trim(),
        });
        navigate(`/espacio-personal/apuntes/${apunteId}`);
      } else {
        await createNote({
          titulo: title.trim(),
          contenido: content.trim(),
          materia_id: subjectId,
          subdivision_id: subdivisionId,
        });
        navigate('/espacio-personal/apuntes');
      }
    } catch (err) {
      if (handleAuth(err)) {
        return;
      }
      const extracted = extractFieldErrors(err);
      setFieldErrors(extracted);
      if (statusOf(err) === 403) {
        setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
      }
      const message = errorMessage(
        err,
        isEditing ? 'No se pudo actualizar el apunte' : 'No se pudo crear el apunte',
      );
      if (!Object.keys(extracted).length || statusOf(err) === 403 || statusOf(err) === 404) {
        setGeneralError(message);
      }
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <section data-testid="note-form-page">
        <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Cargando apunte...
        </p>
      </section>
    );
  }

  return (
    <section data-testid="note-form-page">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
        <div>
          <button
            type="button"
            onClick={() =>
              navigate(
                isEditing && apunteId
                  ? `/espacio-personal/apuntes/${apunteId}`
                  : '/espacio-personal/apuntes',
              )
            }
            className="mb-2 inline-flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-700"
          >
            Volver
          </button>
          <div className="flex items-center gap-2 text-indigo-600">
            <BookOpen className="h-5 w-5" aria-hidden="true" />
            <span className="text-xs font-semibold uppercase tracking-wide">
              {isEditing ? 'Edición de apunte' : 'Nuevo apunte'}
            </span>
          </div>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">
            {isEditing ? 'Editar apunte' : 'Crear apunte'}
          </h1>
        </div>
        <button
          type="button"
          aria-label="Cerrar formulario"
          onClick={() => navigate('/espacio-personal/apuntes')}
          className="rounded-lg border border-slate-300 p-2 text-slate-500 transition hover:bg-slate-50"
        >
          <X className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>

      {authRequired ? (
        <p
          data-testid="auth-required-message"
          role="alert"
          className="mb-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
        >
          Debes iniciar sesión para continuar
        </p>
      ) : null}

      {permissionError ? (
        <div
          data-testid="permission-error"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          <AlertCircle className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{permissionError}</span>
        </div>
      ) : null}

      {generalError ? (
        <div
          data-testid="error-banner"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          <AlertCircle className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{generalError}</span>
        </div>
      ) : null}

      <form
        noValidate
        data-testid="note-form"
        onSubmit={handleSubmit}
        className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div>
          <label htmlFor="note-title" className="mb-1 block text-sm font-medium text-slate-700">
            Título
          </label>
          <input
            id="note-title"
            data-testid="note-title-input"
            type="text"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Ej. Derivadas básicas"
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
          />
          {fieldErrors.titulo || fieldErrors.title ? (
            <p data-testid="note-title-error" className="mt-1 text-xs text-red-600">
              {fieldErrors.titulo || fieldErrors.title}
            </p>
          ) : null}
        </div>

        <div>
          <label htmlFor="note-content" className="mb-1 block text-sm font-medium text-slate-700">
            Contenido
          </label>
          <textarea
            id="note-content"
            data-testid="note-content-input"
            rows={10}
            value={content}
            onChange={(event) => setContent(event.target.value)}
            placeholder="Escribe el contenido del apunte (puedes usar formato enriquecido o HTML)"
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
          />
          <p className="mt-1 text-xs text-slate-400">
            Se conserva el formato enriquecido del contenido.
          </p>
          {fieldErrors.contenido || fieldErrors.content ? (
            <p data-testid="note-content-error" className="mt-1 text-xs text-red-600">
              {fieldErrors.contenido || fieldErrors.content}
            </p>
          ) : null}
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="note-subject" className="mb-1 block text-sm font-medium text-slate-700">
              Materia
            </label>
            <select
              id="note-subject"
              data-testid="note-subject-select"
              value={subjectId}
              disabled={isEditing}
              onChange={(event) => void handleSubjectChange(event.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 disabled:bg-slate-100"
            >
              <option value="">Selecciona una materia</option>
              {subjects.map((subject) => (
                <option key={subject.id} value={subject.id}>
                  {subject.nombre}
                </option>
              ))}
            </select>
            {fieldErrors.materia_id || fieldErrors.subject_id ? (
              <p data-testid="note-subject-error" className="mt-1 text-xs text-red-600">
                {fieldErrors.materia_id || fieldErrors.subject_id}
              </p>
            ) : null}
          </div>
          <div>
            <label htmlFor="note-subdivision" className="mb-1 block text-sm font-medium text-slate-700">
              Subdivisión
            </label>
            <select
              id="note-subdivision"
              data-testid="note-subdivision-select"
              value={subdivisionId}
              disabled={isEditing || !subjectId || loadingSubdivisions}
              onChange={(event) => setSubdivisionId(event.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 disabled:bg-slate-100"
            >
              <option value="">
                {loadingSubdivisions ? 'Cargando subdivisiones...' : 'Selecciona una subdivisión'}
              </option>
              {subdivisions.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.label}
                </option>
              ))}
            </select>
            {fieldErrors.subdivision_id ? (
              <p data-testid="note-subdivision-error" className="mt-1 text-xs text-red-600">
                {fieldErrors.subdivision_id}
              </p>
            ) : null}
          </div>
        </div>

        <div className="flex justify-end gap-2">
          <button
            type="button"
            onClick={() => navigate('/espacio-personal/apuntes')}
            disabled={saving}
            className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
          >
            Cancelar
          </button>
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Save className="h-4 w-4" aria-hidden="true" />
            {saving
              ? 'Guardando...'
              : isEditing
                ? 'Guardar cambios'
                : 'Guardar apunte'}
          </button>
        </div>
      </form>
    </section>
  );
}
