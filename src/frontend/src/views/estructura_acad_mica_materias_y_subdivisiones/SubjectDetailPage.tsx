import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import {
  AlertCircle,
  ArrowDown,
  ArrowUp,
  CheckCircle2,
  ChevronLeft,
  FolderTree,
  Pencil,
  Plus,
  Save,
  Trash2,
  X,
} from 'lucide-react';
import {
  CRITERION_OPTIONS,
  criterionLabel,
  createSubdivision,
  deleteSubdivision,
  flattenSubdivisionsForSelect,
  getSubjectDetail,
  reorderSubdivisions,
  SubdivisionNode,
  SubjectDetail,
  updateCriterion,
  updateSubdivision,
} from './detailHelpers';
import { errorMessage, statusOf } from './helpers';

type SubdivisionModal =
  | { type: 'rename'; node: SubdivisionNode }
  | { type: 'edit'; node: SubdivisionNode }
  | { type: 'delete'; node: SubdivisionNode }
  | null;

export default function SubjectDetailPage() {
  const { materiaId } = useParams<{ materiaId: string }>();
  const navigate = useNavigate();
  const [subject, setSubject] = useState<SubjectDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [generalError, setGeneralError] = useState('');
  const [permissionError, setPermissionError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const [authRequired, setAuthRequired] = useState(false);

  const [criterionSelect, setCriterionSelect] = useState('');
  const [criterionCustom, setCriterionCustom] = useState('');
  const [criterionError, setCriterionError] = useState('');
  const [savingCriterion, setSavingCriterion] = useState(false);

  const [newName, setNewName] = useState('');
  const [parentId, setParentId] = useState('');
  const [createError, setCreateError] = useState('');
  const [creating, setCreating] = useState(false);

  const [modal, setModal] = useState<SubdivisionModal>(null);
  const [modalValue, setModalValue] = useState('');
  const [modalError, setModalError] = useState('');
  const [modalSubmitting, setModalSubmitting] = useState(false);
  const [busyId, setBusyId] = useState<string | null>(null);
  const nameInputRef = useRef<HTMLInputElement | null>(null);

  const syncCriterionInputs = useCallback((value: string | null) => {
    if (!value) {
      setCriterionSelect('');
      setCriterionCustom('');
      return;
    }
    if (CRITERION_OPTIONS.some((option) => option.value === value)) {
      setCriterionSelect(value);
      setCriterionCustom('');
    } else {
      setCriterionSelect('__custom__');
      setCriterionCustom(value);
    }
  }, []);

  const handleApiError = useCallback(
    (err: unknown, fallback: string, target: 'page' | 'modal' = 'page') => {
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
      } else {
        setGeneralError(message);
      }
    },
    [navigate],
  );

  const loadSubject = useCallback(
    async (showLoading = false) => {
      if (!materiaId) {
        return;
      }
      if (showLoading) {
        setLoading(true);
      }
      try {
        const data = await getSubjectDetail(materiaId);
        setSubject(data);
        if (showLoading) {
          syncCriterionInputs(data.criterio_subdivision);
        }
        setGeneralError('');
      } catch (err) {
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
          setSubject(null);
        } else {
          setGeneralError(errorMessage(err, 'No se pudo cargar la materia'));
          setSubject(null);
        }
      } finally {
        if (showLoading) {
          setLoading(false);
        }
      }
    },
    [materiaId, navigate, syncCriterionInputs],
  );

  useEffect(() => {
    let active = true;
    setSubject(null);
    setModal(null);
    setParentId('');
    setNewName('');
    setCreateError('');
    setCriterionError('');
    setGeneralError('');
    setPermissionError('');
    setSuccessMessage('');
    setCriterionSelect('');
    setCriterionCustom('');
    const run = async () => {
      if (!materiaId || !active) {
        return;
      }
      setLoading(true);
      try {
        const data = await getSubjectDetail(materiaId);
        if (active) {
          setSubject(data);
          syncCriterionInputs(data.criterio_subdivision);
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
          setGeneralError(errorMessage(err, 'No se pudo cargar la materia'));
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };
    void run();
    return () => {
      active = false;
    };
  }, [materiaId, navigate, syncCriterionInputs]);

  const handleCriterionSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!subject) {
      return;
    }
    const value = criterionSelect === '__custom__' ? criterionCustom.trim() : criterionSelect.trim();
    if (!value) {
      setCriterionError('El criterio de subdivisión es obligatorio');
      return;
    }
    setSavingCriterion(true);
    setCriterionError('');
    setPermissionError('');
    setGeneralError('');
    setSuccessMessage('');
    try {
      const updated = await updateCriterion(subject.id, value);
      setSubject((prev) =>
        prev ? { ...prev, criterio_subdivision: updated.criterio_subdivision } : prev,
      );
      syncCriterionInputs(updated.criterio_subdivision);
      setSuccessMessage('Criterio de subdivisión guardado');
      await loadSubject();
    } catch (err) {
      handleApiError(err, 'No se pudo guardar el criterio de subdivisión');
    } finally {
      setSavingCriterion(false);
    }
  };

  const handleCreateSubdivision = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!subject) {
      return;
    }
    const trimmed = newName.trim();
    if (!trimmed) {
      setCreateError('El nombre de la subdivisión es obligatorio');
      return;
    }
    setCreateError('');
    setPermissionError('');
    setGeneralError('');
    setSuccessMessage('');
    setCreating(true);
    try {
      const payload: { nombre: string; padre_id?: string } = { nombre: trimmed };
      if (parentId) {
        payload.padre_id = parentId;
      }
      await createSubdivision(subject.id, payload);
      setNewName('');
      setParentId('');
      await loadSubject();
    } catch (err) {
      setCreateError(errorMessage(err, 'No se pudo crear la subdivisión'));
      handleApiError(err, 'No se pudo crear la subdivisión');
    } finally {
      setCreating(false);
    }
  };

  const openModal = (type: 'rename' | 'edit' | 'delete', node: SubdivisionNode) => {
    setModal({ type, node });
    setModalValue(node.nombre);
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
        await deleteSubdivision(modal.node.id);
        setModal(null);
        setSuccessMessage('Subdivisión eliminada correctamente');
        await loadSubject();
      } catch (err) {
        handleApiError(err, 'No se pudo eliminar la subdivisión', 'modal');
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
      await updateSubdivision(modal.node.id, trimmed);
      setModal(null);
      setSuccessMessage(
        modal.type === 'rename' ? 'Subdivisión renombrada' : 'Subdivisión editada',
      );
      await loadSubject();
    } catch (err) {
      handleApiError(err, 'No se pudo actualizar la subdivisión', 'modal');
    } finally {
      setModalSubmitting(false);
    }
  };

  const handleMoveSibling = async (
    siblings: SubdivisionNode[],
    node: SubdivisionNode,
    direction: 'up' | 'down',
  ) => {
    const index = siblings.findIndex((item) => item.id === node.id);
    const targetIndex = direction === 'up' ? index - 1 : index + 1;
    if (index < 0 || targetIndex < 0 || targetIndex >= siblings.length) {
      return;
    }
    const reordered = [...siblings];
    const [moved] = reordered.splice(index, 1);
    reordered.splice(targetIndex, 0, moved);
    setBusyId(node.id);
    setPermissionError('');
    setGeneralError('');
    try {
      await reorderSubdivisions(reordered.map((item) => item.id));
      await loadSubject();
    } catch (err) {
      handleApiError(err, 'No se pudo reordenar la subdivisión');
      await loadSubject();
    } finally {
      setBusyId(null);
    }
  };

  const focusNewSubdivision = (nodeId: string) => {
    setParentId(nodeId);
    setCreateError('');
    nameInputRef.current?.focus();
  };

  const renderNodes = (nodes: SubdivisionNode[], depth: number) => (
    <ul className={depth === 0 ? 'space-y-3' : 'mt-3 space-y-3 border-l-2 border-indigo-100 pl-4'}>
      {nodes.map((node, index) => {
        const isBusy = busyId === node.id;
        return (
          <li
            key={node.id}
            data-testid="subdivision-node"
            className="rounded-xl border border-slate-200 bg-white p-3 shadow-sm"
          >
            <div className="flex flex-wrap items-start justify-between gap-2">
              <p className="text-sm font-semibold text-slate-900">{node.nombre}</p>
              <div className="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  aria-label={`Agregar subdivisión en ${node.nombre}`}
                  onClick={() => focusNewSubdivision(node.id)}
                  className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-2.5 py-1.5 text-xs font-semibold text-white transition hover:bg-indigo-700"
                >
                  <Plus className="h-3.5 w-3.5" aria-hidden="true" />
                  Agregar subdivisión
                </button>
                <button
                  type="button"
                  data-testid="move-subdivision-up"
                  aria-label={`Mover ${node.nombre} arriba`}
                  disabled={index === 0 || isBusy}
                  onClick={() => handleMoveSibling(nodes, node, 'up')}
                  className="inline-flex h-7 w-7 items-center justify-center rounded-lg border border-slate-300 text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  <ArrowUp className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
                <button
                  type="button"
                  data-testid="move-subdivision-down"
                  aria-label={`Mover ${node.nombre} abajo`}
                  disabled={index === nodes.length - 1 || isBusy}
                  onClick={() => handleMoveSibling(nodes, node, 'down')}
                  className="inline-flex h-7 w-7 items-center justify-center rounded-lg border border-slate-300 text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  <ArrowDown className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
                <button
                  type="button"
                  data-testid="rename-subdivision-button"
                  aria-label={`Renombrar ${node.nombre}`}
                  disabled={isBusy}
                  onClick={() => openModal('rename', node)}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                >
                  <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
                  Renombrar
                </button>
                <button
                  type="button"
                  data-testid="edit-subdivision-button"
                  aria-label={`Editar ${node.nombre}`}
                  disabled={isBusy}
                  onClick={() => openModal('edit', node)}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
                >
                  <Save className="h-3.5 w-3.5" aria-hidden="true" />
                  Editar
                </button>
                <button
                  type="button"
                  data-testid="delete-subdivision-button"
                  aria-label={`Eliminar ${node.nombre}`}
                  disabled={isBusy}
                  onClick={() => openModal('delete', node)}
                  className="inline-flex items-center gap-1 rounded-lg border border-red-200 px-2.5 py-1.5 text-xs font-medium text-red-700 transition hover:bg-red-50 disabled:opacity-50"
                >
                  <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                  Eliminar
                </button>
              </div>
            </div>
            {node.children && node.children.length > 0 ? renderNodes(node.children, depth + 1) : null}
          </li>
        );
      })}
    </ul>
  );

  if (loading) {
    return (
      <section data-testid="materia-detalle">
        <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Cargando materia...
        </p>
      </section>
    );
  }

  const subdivisions = subject?.subdivisions ?? [];
  const parentOptions = flattenSubdivisionsForSelect(subdivisions);

  return (
    <section data-testid="materia-detalle">
      <div data-testid="subject-detail">
        <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
          <div>
            <button
              type="button"
              onClick={() => navigate('/espacio-personal/estructura-academica')}
              className="mb-2 inline-flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-700"
            >
              <ChevronLeft className="h-4 w-4" aria-hidden="true" />
              Volver a la estructura
            </button>
            <div className="flex items-center gap-2 text-indigo-600">
              <FolderTree className="h-5 w-5" aria-hidden="true" />
              <span className="text-xs font-semibold uppercase tracking-wide">Detalle de materia</span>
            </div>
            <h1 className="mt-1 text-2xl font-bold text-slate-900">
              {subject?.nombre || 'Materia'}
            </h1>
            {subject ? (
              <span
                data-testid="criterion-badge"
                className="mt-2 inline-flex rounded-full bg-violet-50 px-2.5 py-1 text-xs font-medium text-violet-700"
              >
                {criterionLabel(subject.criterio_subdivision)}
              </span>
            ) : null}
          </div>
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

        {successMessage ? (
          <div
            data-testid="action-success-message"
            role="status"
            className="mb-4 flex items-start gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
          >
            <CheckCircle2 className="h-5 w-5 shrink-0" aria-hidden="true" />
            <span>{successMessage}</span>
          </div>
        ) : null}

        {subject ? (
          <>
            <form
              noValidate
              onSubmit={handleCriterionSubmit}
              className="mb-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <h2 className="text-base font-semibold text-slate-900">Criterio de subdivisión</h2>
              <p className="mt-1 text-sm text-slate-500">
                Elige una opción predefinida o define tu propio criterio.
              </p>
              <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-end">
                <div className="flex-1">
                  <label htmlFor="criterion-select" className="mb-1 block text-sm font-medium text-slate-700">
                    Criterio de subdivisión
                  </label>
                  <select
                    id="criterion-select"
                    data-testid="criterion-select"
                    value={criterionSelect}
                    onChange={(event) => setCriterionSelect(event.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                  >
                    <option value="">Sin criterio</option>
                    {CRITERION_OPTIONS.map((option) => (
                      <option key={option.value} value={option.value}>
                        {option.value}
                      </option>
                    ))}
                    <option value="__custom__">Otro criterio</option>
                  </select>
                  {criterionSelect === '__custom__' ? (
                    <div className="mt-2">
                      <label htmlFor="criterion-custom" className="mb-1 block text-sm font-medium text-slate-700">
                        Criterio personalizado
                      </label>
                      <input
                        id="criterion-custom"
                        data-testid="criterion-custom-input"
                        type="text"
                        value={criterionCustom}
                        onChange={(event) => setCriterionCustom(event.target.value)}
                        placeholder="Ej. por semanas"
                        className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                      />
                    </div>
                  ) : null}
                  {criterionError ? (
                    <p data-testid="criterion-error" className="mt-1 text-xs text-red-600">
                      {criterionError}
                    </p>
                  ) : null}
                </div>
                <button
                  type="submit"
                  disabled={savingCriterion}
                  className="rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {savingCriterion ? 'Guardando...' : 'Guardar criterio'}
                </button>
              </div>
            </form>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="mb-4 text-base font-semibold text-slate-900">Subdivisiones</h2>
              <div data-testid="subdivisiones-list">
                {subdivisions.length === 0 ? (
                  <p
                    data-testid="subdivisiones-empty-state"
                    className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-8 text-center text-sm text-slate-500"
                  >
                    No hay subdivisiones
                  </p>
                ) : (
                  renderNodes(subdivisions, 0)
                )}
              </div>
            </div>
            <form
              noValidate
              data-testid="create-subdivision-form"
              onSubmit={handleCreateSubdivision}
              className="mb-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <h2 className="text-base font-semibold text-slate-900">Nueva subdivisión</h2>
              <p className="mt-1 text-sm text-slate-500">
                Crea capítulos, unidades o cualquier nivel jerárquico que necesites.
              </p>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                <div>
                  <label htmlFor="subdivision-name" className="mb-1 block text-sm font-medium text-slate-700">
                    Nombre de la subdivisión
                  </label>
                  <input
                    ref={nameInputRef}
                    id="subdivision-name"
                    data-testid="subdivision-name-input"
                    type="text"
                    value={newName}
                    onChange={(event) => setNewName(event.target.value)}
                    placeholder="Ej. Capítulo 1"
                    className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                  />
                </div>
                <div>
                  <label htmlFor="parent-subdivision-select" className="mb-1 block text-sm font-medium text-slate-700">
                    Subdivisión padre
                  </label>
                  <select
                    id="parent-subdivision-select"
                    data-testid="parent-subdivision-select"
                    value={parentId}
                    onChange={(event) => setParentId(event.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                  >
                    <option value="">Sin subdivisión padre</option>
                    {parentOptions.map((option) => (
                      <option key={option.node.id} value={option.node.id}>
                        {`Nivel ${option.depth + 1}: ${option.node.nombre.replace(/ /g, '\u200b ')}`}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
              {createError ? (
                <p role="alert" data-testid="subdivision-error" className="mt-2 text-sm text-red-600">
                  {createError}
                </p>
              ) : null}
              <div className="mt-4">
                <button
                  type="submit"
                  disabled={creating}
                  className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  <Plus className="h-4 w-4" aria-hidden="true" />
                  {creating ? 'Creando...' : 'Crear subdivisión'}
                </button>
              </div>
            </form>

          </>
        ) : (
          <div
            data-testid="subject-detail-empty"
            className="rounded-2xl border border-dashed border-slate-300 bg-white px-4 py-10 text-center text-sm text-slate-500"
          >
            No se pudo mostrar el detalle de la materia.
          </div>
        )}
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
                  ? 'Renombrar subdivisión'
                  : modal.type === 'edit'
                    ? 'Editar subdivisión'
                    : 'Eliminar subdivisión'}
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
                  ¿Seguro que deseas eliminar <strong>{modal.node.nombre}</strong>? También se
                  eliminarán todas sus subdivisiones hijas.
                </p>
              ) : (
                <div>
                  <label htmlFor="subdivision-modal-name" className="mb-1 block text-sm font-medium text-slate-700">
                    {modal.type === 'rename' ? 'Nuevo nombre' : 'Nombre'}
                  </label>
                  <input
                    id="subdivision-modal-name"
                    data-testid="rename-subdivision-input"
                    type="text"
                    value={modalValue}
                    onChange={(event) => setModalValue(event.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                  />
                </div>
              )}

              {modalError ? (
                <p
                  role="alert"
                  data-testid="modal-error"
                  className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
                >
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
                  data-testid={modal.type === 'delete' ? 'confirm-delete-subdivision' : 'save-subdivision-button'}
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
