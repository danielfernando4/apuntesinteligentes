import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  ArrowDown,
  ArrowUp,
  CheckCircle2,
  FolderOpen,
  FolderTree,
  Pencil,
  Plus,
  Save,
  Trash2,
  X,
} from 'lucide-react';
import { extractFieldErrors } from '../acceso_y_espacio_personal_del_estudiante/types';
import {
  CRITERION_OPTIONS,
  criterionLabel,
  createSubject,
  deleteSubject,
  getStructure,
  reorderSubjects,
  SubjectDetail,
  updateCriterion,
  updateSubject,
} from './api';
import { errorMessage, statusOf } from './helpers';

type ModalState =
  | { type: 'rename'; subject: SubjectDetail }
  | { type: 'edit'; subject: SubjectDetail }
  | { type: 'delete'; subject: SubjectDetail }
  | null;

export default function StructurePage() {
  const navigate = useNavigate();
  const [subjects, setSubjects] = useState<SubjectDetail[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [generalError, setGeneralError] = useState('');
  const [fieldError, setFieldError] = useState('');
  const [permissionError, setPermissionError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const [authRequired, setAuthRequired] = useState(false);
  const [newName, setNewName] = useState('');
  const [creating, setCreating] = useState(false);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [modal, setModal] = useState<ModalState>(null);
  const [modalValue, setModalValue] = useState('');
  const [modalCriterion, setModalCriterion] = useState('');
  const [modalError, setModalError] = useState('');
  const [modalSubmitting, setModalSubmitting] = useState(false);
  const [criterionEditId, setCriterionEditId] = useState<string | null>(null);
  const [criterionValue, setCriterionValue] = useState('');
  const [criterionError, setCriterionError] = useState('');

  const handleApiError = useCallback(
    (err: unknown, fallback: string, target: 'page' | 'modal' | 'criterion' = 'page') => {
      const status = statusOf(err);
      if (status === 401) {
        setAuthRequired(true);
        navigate('/login', {
          replace: true,
          state: { message: 'Debes iniciar sesión nuevamente' },
        });
        return;
      }
      const message = errorMessage(err, fallback);
      if (status === 403) {
        const denied = message || 'No tienes permiso para acceder a esos datos';
        if (target === 'modal') {
          setModalError(denied);
        } else {
          setPermissionError(denied);
        }
        return;
      }
      if (status === 404) {
        const notFound = 'El elemento no existe';
        if (target === 'modal') {
          setModalError(notFound);
        } else {
          setGeneralError(notFound);
        }
        return;
      }
      if (target === 'modal') {
        setModalError(message);
      } else if (target === 'criterion') {
        setCriterionError(message);
      } else {
        setGeneralError(message);
      }
    },
    [navigate],
  );

  const refresh = useCallback(async () => {
    const data = await getStructure();
    setSubjects(data);
  }, []);

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      setGeneralError('');
      setPermissionError('');
      try {
        const data = await getStructure();
        if (active) {
          setSubjects(data);
        }
      } catch (err) {
        if (!active) {
          return;
        }
        const status = statusOf(err);
        if (status === 401) {
          setAuthRequired(true);
          navigate('/login', {
            replace: true,
            state: { message: 'Debes iniciar sesión nuevamente' },
          });
          return;
        }
        if (status === 403) {
          setPermissionError(errorMessage(err, 'No tienes permiso para acceder a esos datos'));
        } else {
          setGeneralError(errorMessage(err, 'No se pudo cargar tu estructura académica'));
        }
        setSubjects([]);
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

  const handleCreate = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmed = newName.trim();
    if (!trimmed) {
      setFieldError('El nombre de la materia es obligatorio');
      setGeneralError('El nombre de la materia es obligatorio');
      return;
    }
    setFieldError('');
    setGeneralError('');
    setPermissionError('');
    setSuccessMessage('');
    setCreating(true);
    try {
      await createSubject(trimmed);
      setNewName('');
      await refresh();
    } catch (err) {
      const fieldErrors = extractFieldErrors(err);
      if (fieldErrors.name || fieldErrors.nombre) {
        setFieldError(fieldErrors.name || fieldErrors.nombre);
      }
      handleApiError(err, 'No se pudo crear la materia');
    } finally {
      setCreating(false);
    }
  };

  const handleMove = async (subject: SubjectDetail, direction: 'up' | 'down') => {
    if (!subjects) {
      return;
    }
    const index = subjects.findIndex((item) => item.id === subject.id);
    const targetIndex = direction === 'up' ? index - 1 : index + 1;
    if (index < 0 || targetIndex < 0 || targetIndex >= subjects.length) {
      return;
    }
    const reordered = [...subjects];
    const [moved] = reordered.splice(index, 1);
    reordered.splice(targetIndex, 0, moved);
    setSubjects(reordered);
    setBusyId(subject.id);
    setGeneralError('');
    setPermissionError('');
    try {
      await reorderSubjects(reordered.map((item) => item.id));
      await refresh();
    } catch (err) {
      handleApiError(err, 'No se pudo reordenar las materias');
      try {
        await refresh();
      } catch {
        setSubjects(subjects);
      }
    } finally {
      setBusyId(null);
    }
  };

  const openModal = (type: 'rename' | 'edit' | 'delete', subject: SubjectDetail) => {
    setModal({ type, subject });
    setModalValue(subject.nombre);
    setModalCriterion(subject.criterio_subdivision || '');
    setModalError('');
  };

  const closeModal = () => {
    if (modalSubmitting) {
      return;
    }
    setModal(null);
    setModalError('');
  };

  const handleModalSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!modal) {
      return;
    }
    if (modal.type === 'delete') {
      setModalSubmitting(true);
      setModalError('');
      try {
        await deleteSubject(modal.subject.id);
        setModal(null);
        setSuccessMessage(`Materia "${modal.subject.nombre}" eliminada correctamente`);
        await refresh();
      } catch (err) {
        handleApiError(err, 'No se pudo eliminar la materia', 'modal');
      } finally {
        setModalSubmitting(false);
      }
      return;
    }
    const trimmed = modalValue.trim();
    if (!trimmed) {
      setModalError('El nombre es obligatorio');
      return;
    }
    setModalSubmitting(true);
    setModalError('');
    try {
      if (modal.type === 'rename') {
        await updateSubject(modal.subject.id, { nombre: trimmed });
        setSuccessMessage('Nombre actualizado correctamente');
      } else {
        const criterion = modalCriterion.trim();
        await updateSubject(modal.subject.id, {
          nombre: trimmed,
          criterio_subdivision: criterion === '' ? null : criterion,
        });
        setSuccessMessage('Materia actualizada correctamente');
      }
      setModal(null);
      await refresh();
    } catch (err) {
      handleApiError(err, 'No se pudo actualizar la materia', 'modal');
    } finally {
      setModalSubmitting(false);
    }
  };

  const openCriterion = (subject: SubjectDetail) => {
    setCriterionEditId(subject.id);
    setCriterionValue(subject.criterio_subdivision || '');
    setCriterionError('');
  };

  const handleCriterionSubmit = async (
    event: React.FormEvent<HTMLFormElement>,
    subject: SubjectDetail,
  ) => {
    event.preventDefault();
    const trimmed = criterionValue.trim();
    if (!trimmed) {
      setCriterionError('El criterio de subdivisión es obligatorio');
      return;
    }
    setBusyId(subject.id);
    setCriterionError('');
    setPermissionError('');
    try {
      await updateCriterion(subject.id, trimmed);
      setCriterionEditId(null);
      setSuccessMessage('Criterio de subdivisión actualizado');
      await refresh();
    } catch (err) {
      handleApiError(err, 'No se pudo guardar el criterio', 'criterion');
    } finally {
      setBusyId(null);
    }
  };

  if (loading && subjects === null) {
    return (
      <section data-testid="academic-structure-page">
        <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Cargando estructura académica...
        </p>
      </section>
    );
  }

  const list = subjects ?? [];

  return (
    <section data-testid="academic-structure-page">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-indigo-600">
            <FolderTree className="h-5 w-5" aria-hidden="true" />
            <span className="text-xs font-semibold uppercase tracking-wide">Organización de estudio</span>
          </div>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">Estructura académica</h1>
          <p className="mt-1 text-sm text-slate-500">
            Crea tus materias, define su criterio de subdivisión y organiza jerarquías a tu medida.
          </p>
        </div>
        <button
          type="button"
          onClick={() => navigate('/espacio-personal')}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
        >
          Volver al espacio personal
        </button>
      </div>

      {authRequired ? (
        <p data-testid="auth-required-message" role="alert" className="mb-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800">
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

      {successMessage ? (
        <div
          data-testid="subject-deleted-message"
          role="status"
          className="mb-4 flex items-start gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{successMessage}</span>
        </div>
      ) : null}

      <form
        noValidate
        data-testid="create-subject-form"
        onSubmit={handleCreate}
        className="mb-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
      >
        <h2 className="text-base font-semibold text-slate-900">Nueva materia</h2>
        <p className="mt-1 text-sm text-slate-500">Cada materia se asocia únicamente a tu cuenta.</p>
        <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex-1">
            <label htmlFor="create-subject-name" className="mb-1 block text-sm font-medium text-slate-700">
              Nombre de la materia
            </label>
            <input
              id="create-subject-name"
              data-testid="subject-name-input"
              name="nombre"
              type="text"
              value={newName}
              onChange={(event) => setNewName(event.target.value)}
              placeholder="Ej. Matemáticas"
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
            />
            {fieldError ? (
              <p data-testid="subject-name-error" className="mt-1 text-xs text-red-600">
                {fieldError}
              </p>
            ) : null}
          </div>
          <button
            type="submit"
            disabled={creating}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            {creating ? 'Creando...' : 'Crear materia'}
          </button>
        </div>
      </form>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900">Mis materias</h2>
          <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700">
            {list.length} {list.length === 1 ? 'materia' : 'materias'}
          </span>
        </div>
        <ul data-testid="academic-structure-list" className="space-y-3">
          {list.length === 0 ? (
            <li
              data-testid="structure-empty-state"
              className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-8 text-center text-sm text-slate-500"
            >
              No tienes materias registradas todavía. Crea tu primera materia para empezar.
            </li>
          ) : (
            list.map((subject, index) => {
              const isBusy = busyId === subject.id;
              const isCriterionEditing = criterionEditId === subject.id;
              return (
                <li
                  key={subject.id}
                  data-testid="materia-item"
                  className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <h3 className="text-base font-semibold text-slate-900">{subject.nombre}</h3>
                        <span
                          data-testid={`criterion-badge-${subject.id}`}
                          className="rounded-full bg-violet-50 px-2.5 py-1 text-xs font-medium text-violet-700"
                        >
                          {criterionLabel(subject.criterio_subdivision)}
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-400">
                        {subject.subdivisions.length === 0
                          ? 'Sin subdivisiones'
                          : `${subject.subdivisions.length} subdivisión(es) de nivel superior`}
                      </p>
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <button
                        type="button"
                        aria-label={`Abrir materia ${subject.nombre}`}
                        onClick={() =>
                          navigate(`/espacio-personal/estructura-academica/materias/${subject.id}`)
                        }
                        className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-slate-700"
                      >
                        <FolderOpen className="h-3.5 w-3.5" aria-hidden="true" />
                        Abrir
                      </button>
                      <button
                        type="button"
                        data-testid="move-subject-up"
                        aria-label={`Mover ${subject.nombre} arriba`}
                        disabled={index === 0 || isBusy}
                        onClick={() => handleMove(subject, 'up')}
                        className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-slate-300 text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
                      >
                        <ArrowUp className="h-4 w-4" aria-hidden="true" />
                      </button>
                      <button
                        type="button"
                        data-testid="move-subject-down"
                        aria-label={`Mover ${subject.nombre} abajo`}
                        disabled={index === list.length - 1 || isBusy}
                        onClick={() => handleMove(subject, 'down')}
                        className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-slate-300 text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
                      >
                        <ArrowDown className="h-4 w-4" aria-hidden="true" />
                      </button>
                      <button
                        type="button"
                        data-testid="rename-subject-button"
                        aria-label={`Renombrar ${subject.nombre}`}
                        disabled={isBusy}
                        onClick={() => openModal('rename', subject)}
                        className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                      >
                        <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
                        Renombrar
                      </button>
                      <button
                        type="button"
                        data-testid="edit-subject-button"
                        aria-label={`Editar ${subject.nombre}`}
                        disabled={isBusy}
                        onClick={() => openModal('edit', subject)}
                        className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                      >
                        <Save className="h-3.5 w-3.5" aria-hidden="true" />
                        Editar
                      </button>
                      <button
                        type="button"
                        data-testid="delete-subject-button"
                        aria-label={`Eliminar materia ${subject.nombre}`}
                        disabled={isBusy}
                        onClick={() => openModal('delete', subject)}
                        className="inline-flex items-center gap-1.5 rounded-lg border border-red-200 px-3 py-1.5 text-xs font-medium text-red-700 transition hover:bg-red-50 disabled:opacity-50"
                      >
                        <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                        Eliminar materia
                      </button>
                    </div>
                  </div>

                  <div className="mt-3 border-t border-slate-100 pt-3">
                    {isCriterionEditing ? (
                      <form
                        noValidate
                        onSubmit={(event) => handleCriterionSubmit(event, subject)}
                        className="flex flex-col gap-2 sm:flex-row sm:items-end"
                      >
                        <div className="flex-1">
                          <label
                            htmlFor={`criterion-input-${subject.id}`}
                            className="mb-1 block text-sm font-medium text-slate-700"
                          >
                            Criterio de subdivisión
                          </label>
                          <input
                            id={`criterion-input-${subject.id}`}
                            data-testid="criterion-input"
                            list="criterion-options"
                            value={criterionValue}
                            onChange={(event) => setCriterionValue(event.target.value)}
                            placeholder="capitulos, unidades, meses, subtemas u otro"
                            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                          />
                          <datalist id="criterion-options">
                            {CRITERION_OPTIONS.map((option) => (
                              <option key={option.value} value={option.value} />
                            ))}
                          </datalist>
                          {criterionError ? (
                            <p className="mt-1 text-xs text-red-600">{criterionError}</p>
                          ) : null}
                        </div>
                        <div className="flex items-center gap-2">
                          <button
                            type="submit"
                            disabled={isBusy}
                            className="rounded-lg bg-indigo-600 px-3 py-2 text-xs font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60"
                          >
                            Guardar criterio
                          </button>
                          <button
                            type="button"
                            onClick={() => setCriterionEditId(null)}
                            className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
                          >
                            Cancelar
                          </button>
                        </div>
                      </form>
                    ) : (
                      <button
                        type="button"
                        onClick={() => openCriterion(subject)}
                        className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
                      >
                        Definir criterio de subdivisión
                      </button>
                    )}
                  </div>
                </li>
              );
            })
          )}
        </ul>
      </div>

      {modal ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 px-4 py-6">
          <div
            role="dialog"
            aria-modal="true"
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl"
          >
            <div className="flex items-start justify-between gap-4">
              <h2 className="text-lg font-semibold text-slate-900">
                {modal.type === 'rename'
                  ? 'Renombrar materia'
                  : modal.type === 'edit'
                    ? 'Editar materia'
                    : 'Eliminar materia'}
              </h2>
              <button
                type="button"
                aria-label="Cerrar"
                onClick={closeModal}
                className="rounded-lg p-1 text-slate-400 transition hover:bg-slate-100 hover:text-slate-600"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>

            <form noValidate onSubmit={handleModalSubmit} className="mt-4 space-y-4">
              {modal.type === 'delete' ? (
                <p className="text-sm text-slate-600">
                  ¿Seguro que deseas eliminar la materia <strong>{modal.subject.nombre}</strong>? Se
                  eliminarán también todas sus subdivisiones.
                </p>
              ) : (
                <>
                  <div>
                    <label htmlFor="modal-subject-name" className="mb-1 block text-sm font-medium text-slate-700">
                      {modal.type === 'rename' ? 'Nuevo nombre' : 'Nombre'}
                    </label>
                    <input
                      id="modal-subject-name"
                      data-testid="rename-subject-input"
                      type="text"
                      value={modalValue}
                      onChange={(event) => setModalValue(event.target.value)}
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                    />
                  </div>
                  {modal.type === 'edit' ? (
                    <div>
                      <label htmlFor="modal-subject-criterion" className="mb-1 block text-sm font-medium text-slate-700">
                        Criterio de subdivisión
                      </label>
                      <input
                        id="modal-subject-criterion"
                        data-testid="edit-subject-criterion"
                        type="text"
                        value={modalCriterion}
                        onChange={(event) => setModalCriterion(event.target.value)}
                        placeholder="capitulos, unidades, meses, subtemas u otro"
                        className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                      />
                    </div>
                  ) : null}
                </>
              )}

              {modalError ? (
                <p role="alert" data-testid="modal-error" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                  {modalError}
                </p>
              ) : null}

              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={closeModal}
                  disabled={modalSubmitting}
                  className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  data-testid={modal.type === 'delete' ? 'delete-subject-confirm' : 'save-subject-button'}
                  disabled={modalSubmitting}
                  className={
                    modal.type === 'delete'
                      ? 'rounded-lg bg-red-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-red-700 disabled:opacity-60'
                      : 'rounded-lg bg-indigo-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60'
                  }
                >
                  {modalSubmitting
                    ? 'Guardando...'
                    : modal.type === 'delete'
                      ? 'Confirmar eliminación'
                      : modal.type === 'rename'
                        ? 'Guardar nombre'
                        : 'Guardar cambios'}
                </button>
              </div>
            </form>
          </div>
        </div>
      ) : null}
    </section>
  );
}
