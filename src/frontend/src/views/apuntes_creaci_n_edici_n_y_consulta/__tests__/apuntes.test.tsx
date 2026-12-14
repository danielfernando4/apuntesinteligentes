import React from 'react';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { apiRequest } from '@/api/client';
import { AppRoutes } from '@/App';

vi.mock('@/api/client', () => ({
  apiRequest: vi.fn(),
  API_BASE: '/api',
  setOnUnauthorized: vi.fn(),
}));

const AUTH_BASE = '/acceso_y_espacio_personal_del_estudiante';
const NOTES_BASE = '/api/apuntes_creaci_n_edici_n_y_consulta';
const STRUCTURE_BASE = '/api/estructura_acad_mica_materias_y_subdivisiones';

const sessionStudent = {
  student_id: '11111111-1111-1111-1111-111111111111',
  email: 'estudiante@example.com',
  username: 'estudiante',
  academic_unit: 'Universidad Nacional',
  full_name: 'Estudiante',
  user_type: 'estudiante',
  expires_at: '2030-01-01T00:00:00Z',
};

interface FakeSubject {
  id: string;
  student_id: string;
  nombre: string;
  criterio_subdivision: string | null;
  orden: number;
  creada_en: string;
}

interface FakeSubdivision {
  id: string;
  nombre: string;
  materia_id: string;
  padre_id: string | null;
  orden: number;
}

interface FakeNote {
  id: string;
  student_id: string;
  titulo: string;
  contenido: string;
  materia_id: string;
  subdivision_id: string;
  creado_en: string;
  actualizado_en: string;
}

interface FakeState {
  subjects: FakeSubject[];
  subdivisions: FakeSubdivision[];
  notes: FakeNote[];
  forbiddenNoteIds?: string[];
  noteDetailStatus?: number;
}

function apiError(status: number, detail: string) {
  const error = new Error(detail) as Error & { status: number };
  error.status = status;
  return error;
}

function buildSubdivisionTree(
  items: FakeSubdivision[],
  subjectId: string,
  parentId: string | null = null,
): any[] {
  return items
    .filter((item) => item.materia_id === subjectId && item.padre_id === parentId)
    .sort((a, b) => a.orden - b.orden || a.id.localeCompare(b.id))
    .map((item) => ({
      ...item,
      children: buildSubdivisionTree(items, subjectId, item.id),
    }));
}

function noteOut(state: FakeState, note: FakeNote) {
  const subject = state.subjects.find((item) => item.id === note.materia_id);
  const subdivision = state.subdivisions.find((item) => item.id === note.subdivision_id);
  const subjectName = subject?.nombre || '';
  const subdivisionName = subdivision?.nombre || '';
  return {
    ...note,
    subject_id: note.materia_id,
    materia_nombre: subjectName,
    subject_name: subjectName,
    subdivision_nombre: subdivisionName,
    subdivision_name: subdivisionName,
    creado_en: note.creado_en,
    actualizado_en: note.actualizado_en,
  };
}

function buildNavigation(state: FakeState) {
  const buildSubdivisionNode = (item: FakeSubdivision): any => {
    const children = state.subdivisions
      .filter((sub) => sub.padre_id === item.id)
      .sort((a, b) => a.orden - b.orden)
      .map(buildSubdivisionNode);
    const notes = state.notes
      .filter((note) => note.subdivision_id === item.id)
      .map((note) => noteOut(state, note));
    return {
      id: item.id,
      nombre: item.nombre,
      materia_id: item.materia_id,
      padre_id: item.padre_id,
      orden: item.orden,
      children,
      subdivisiones: children,
      apuntes: notes,
      notes,
    };
  };
  return [...state.subjects]
    .sort((a, b) => a.orden - b.orden)
    .map((subject) => {
      const subdivisiones = state.subdivisions
        .filter((sub) => sub.materia_id === subject.id && sub.padre_id === null)
        .sort((a, b) => a.orden - b.orden)
        .map(buildSubdivisionNode);
      const notes = state.notes
        .filter((note) => note.materia_id === subject.id)
        .map((note) => noteOut(state, note));
      return {
        ...subject,
        subdivisiones,
        subdivisions: subdivisiones,
        children: subdivisiones,
        apuntes: notes,
        notes,
      };
    });
}

function descendantIds(state: FakeState, rootId: string): Set<string> {
  const result = new Set<string>([rootId]);
  let changed = true;
  while (changed) {
    changed = false;
    for (const item of state.subdivisions) {
      if (item.padre_id && result.has(item.padre_id) && !result.has(item.id)) {
        result.add(item.id);
        changed = true;
      }
    }
  }
  return result;
}

function createApiMock(state: FakeState) {
  return async (path: string, options: RequestInit = {}) => {
    const method = String(options.method || 'GET').toUpperCase();
    const body = options.body ? JSON.parse(String(options.body)) : undefined;
    if (path === `${AUTH_BASE}/auth/sesion` || path === `${AUTH_BASE}/auth/me`) {
      return sessionStudent;
    }
    if (path === `${AUTH_BASE}/preferencias`) {
      return { theme: 'claro', language: 'es', note_format: 'markdown' };
    }
    if (path === `${STRUCTURE_BASE}/materias` && method === 'GET') {
      return [...state.subjects].sort((a, b) => a.orden - b.orden);
    }
    const subdivisionsMatch = path.match(
      new RegExp(`^${STRUCTURE_BASE}/materias/([^/]+)/subdivisiones$`),
    );
    if (subdivisionsMatch && method === 'GET') {
      return buildSubdivisionTree(state.subdivisions, subdivisionsMatch[1]);
    }
    const subjectDetailMatch = path.match(
      new RegExp(`^${STRUCTURE_BASE}/subjects/([^/]+)$`),
    );
    if (subjectDetailMatch && method === 'GET') {
      const subject = state.subjects.find((item) => item.id === subjectDetailMatch[1]);
      if (!subject) {
        throw apiError(404, 'La materia no existe');
      }
      return {
        ...subject,
        subdivisions: buildSubdivisionTree(state.subdivisions, subject.id),
      };
    }
    const deleteSubdivisionMatch = path.match(
      new RegExp(`^${STRUCTURE_BASE}/subdivisions/([^/]+)$`),
    );
    if (deleteSubdivisionMatch && method === 'DELETE') {
      const ids = descendantIds(state, deleteSubdivisionMatch[1]);
      state.subdivisions = state.subdivisions.filter((item) => !ids.has(item.id));
      state.notes = state.notes.filter((note) => !ids.has(note.subdivision_id));
      return undefined;
    }
    if (path === `${NOTES_BASE}/navegacion` && method === 'GET') {
      return buildNavigation(state);
    }
    if (path === `${NOTES_BASE}/notes` && method === 'GET') {
      return state.notes.map((note) => noteOut(state, note));
    }
    if (path.startsWith(`${NOTES_BASE}/buscar?`) && method === 'GET') {
      const query = new URLSearchParams(path.split('?')[1] || '');
      const q = (query.get('q') || '').toLowerCase();
      return state.notes
        .filter(
          (note) =>
            note.titulo.toLowerCase().includes(q) ||
            note.contenido.toLowerCase().includes(q),
        )
        .map((note) => noteOut(state, note));
    }
    if (path.startsWith(`${NOTES_BASE}/apuntes?`) && method === 'GET') {
      const query = new URLSearchParams(path.split('?')[1] || '');
      const q = (query.get('q') || '').toLowerCase();
      const subjectId = query.get('materia_id') || '';
      const subdivisionId = query.get('subdivision_id') || '';
      let allowedSubdivisions: Set<string> | null = null;
      if (subjectId) {
        allowedSubdivisions = new Set(
          state.subdivisions
            .filter((item) => item.materia_id === subjectId)
            .map((item) => item.id),
        );
      }
      if (subdivisionId) {
        allowedSubdivisions = descendantIds(state, subdivisionId);
      }
      return state.notes
        .filter((note) => {
          const matchesText =
            !q ||
            note.titulo.toLowerCase().includes(q) ||
            note.contenido.toLowerCase().includes(q);
          const matchesSubject = !subjectId || note.materia_id === subjectId;
          const matchesSubdivision =
            !allowedSubdivisions || allowedSubdivisions.has(note.subdivision_id);
          return matchesText && matchesSubject && matchesSubdivision;
        })
        .map((note) => noteOut(state, note));
    }
    if (path === `${NOTES_BASE}/apuntes` && method === 'POST') {
      const created: FakeNote = {
        id: `n${state.notes.length + 1}`,
        student_id: sessionStudent.student_id,
        titulo: body?.titulo || '',
        contenido: body?.contenido || '',
        materia_id: body?.materia_id || '',
        subdivision_id: body?.subdivision_id || '',
        creado_en: '2026-01-01T00:00:00Z',
        actualizado_en: '2026-01-01T00:00:00Z',
      };
      state.notes.push(created);
      return noteOut(state, created);
    }
    const subjectNotesMatch = path.match(
      new RegExp(`^${NOTES_BASE}/materias/([^/]+)/apuntes$`),
    );
    if (subjectNotesMatch && method === 'GET') {
      const subject = state.subjects.find((item) => item.id === subjectNotesMatch[1]);
      const nav = buildNavigation(state).find((item) => item.id === subjectNotesMatch[1]);
      return {
        materia_id: subjectNotesMatch[1],
        materia_nombre: subject?.nombre || '',
        subdivisiones: nav?.subdivisiones || [],
        apuntes: state.notes
          .filter((note) => note.materia_id === subjectNotesMatch[1])
          .map((note) => noteOut(state, note)),
      };
    }
    const subdivisionNotesMatch = path.match(
      new RegExp(`^${NOTES_BASE}/subdivisiones/([^/]+)/apuntes$`),
    );
    if (subdivisionNotesMatch && method === 'GET') {
      const subdivision = state.subdivisions.find(
        (item) => item.id === subdivisionNotesMatch[1],
      );
      const children = state.subdivisions
        .filter((item) => item.padre_id === subdivisionNotesMatch[1])
        .map((item) => ({
          ...item,
          children: [],
          apuntes: state.notes
            .filter((note) => note.subdivision_id === item.id)
            .map((note) => noteOut(state, note)),
        }));
      return {
        id: subdivisionNotesMatch[1],
        nombre: subdivision?.nombre || '',
        materia_id: subdivision?.materia_id || '',
        padre_id: subdivision?.padre_id || null,
        subdivisiones: children,
        apuntes: state.notes
          .filter((note) => note.subdivision_id === subdivisionNotesMatch[1])
          .map((note) => noteOut(state, note)),
      };
    }
    const locationMatch = path.match(
      new RegExp(`^${NOTES_BASE}/apuntes/([^/]+)/ubicacion$`),
    );
    if (locationMatch && method === 'PATCH') {
      const note = state.notes.find((item) => item.id === locationMatch[1]);
      if (!note) {
        throw apiError(404, 'El apunte no existe');
      }
      note.materia_id = body?.materia_id || note.materia_id;
      note.subdivision_id = body?.subdivision_id || note.subdivision_id;
      return noteOut(state, note);
    }
    const noteMatch = path.match(new RegExp(`^${NOTES_BASE}/apuntes/([^/]+)$`));
    if (noteMatch) {
      const note = state.notes.find((item) => item.id === noteMatch[1]);
      if (noteMatch[1] === 'ajeno') {
        throw apiError(403, 'No tienes permiso para acceder a estos datos');
      }
      if (!note) {
        throw apiError(404, 'El apunte no existe');
      }
      if (state.forbiddenNoteIds?.includes(note.id)) {
        throw apiError(403, 'No tienes permiso para acceder a estos datos');
      }
      if (method === 'GET') {
        return noteOut(state, note);
      }
      if (method === 'PATCH') {
        if (body && 'titulo' in body) {
          note.titulo = body.titulo;
        }
        if (body && 'contenido' in body) {
          note.contenido = body.contenido;
        }
        return noteOut(state, note);
      }
      if (method === 'DELETE') {
        state.notes = state.notes.filter((item) => item.id !== note.id);
        return undefined;
      }
    }
    throw new Error(`Unexpected call ${method} ${path}`);
  };
}

function renderAt(entry: string) {
  return render(
    <MemoryRouter initialEntries={[entry]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

function seedState(): FakeState {
  return {
    subjects: [
      {
        id: 's1',
        student_id: sessionStudent.student_id,
        nombre: 'Matemáticas',
        criterio_subdivision: 'Unidades',
        orden: 0,
        creada_en: '2026-01-01T00:00:00Z',
      },
      {
        id: 's2',
        student_id: sessionStudent.student_id,
        nombre: 'Física',
        criterio_subdivision: 'Unidades',
        orden: 1,
        creada_en: '2026-01-02T00:00:00Z',
      },
    ],
    subdivisions: [
      {
        id: 'd1',
        nombre: 'Unidad 1',
        materia_id: 's1',
        padre_id: null,
        orden: 0,
      },
      {
        id: 'd2',
        nombre: 'Unidad 2',
        materia_id: 's1',
        padre_id: null,
        orden: 1,
      },
      {
        id: 'd3',
        nombre: 'Física 1',
        materia_id: 's2',
        padre_id: null,
        orden: 0,
      },
    ],
    notes: [
      {
        id: 'n1',
        student_id: sessionStudent.student_id,
        titulo: 'Derivadas básicas',
        contenido: 'Reglas de derivación para funciones polinómicas.',
        materia_id: 's1',
        subdivision_id: 'd1',
        creado_en: '2026-01-01T00:00:00Z',
        actualizado_en: '2026-01-01T00:00:00Z',
      },
    ],
  };
}

let state: FakeState;

beforeEach(() => {
  vi.mocked(apiRequest).mockReset();
  state = seedState();
  vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
});

describe('apuntes UI', () => {
  it('test_ui_req_01_create_note_flow', async () => {
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes/nuevo');
    await screen.findByTestId('note-form');
    await user.type(screen.getByLabelText('Título'), 'Integrales básicas');
    await user.type(screen.getByLabelText('Contenido'), 'Reglas de integración.');
    await waitFor(() =>
      expect(screen.getByRole('option', { name: 'Matemáticas' })).toBeInTheDocument(),
    );
    await user.selectOptions(screen.getByLabelText('Materia'), 's1');
    await waitFor(() =>
      expect(screen.getByRole('option', { name: 'Unidad 1' })).toBeInTheDocument(),
    );
    await user.selectOptions(screen.getByLabelText('Subdivisión'), 'd1');
    await user.click(screen.getByRole('button', { name: 'Guardar apunte' }));
    await screen.findByText('Integrales básicas');
    expect(screen.getByTestId('apuntes-list')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith(
      `${NOTES_BASE}/apuntes`,
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_02_edit_note_flow', async () => {
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes/n1/editar');
    await screen.findByTestId('note-form');
    const titleInput = screen.getByLabelText('Título');
    await user.clear(titleInput);
    await user.type(titleInput, 'Derivadas actualizadas');
    const contentInput = screen.getByLabelText('Contenido');
    await user.clear(contentInput);
    await user.type(contentInput, 'Contenido actualizado.');
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));
    await screen.findByText('Derivadas actualizadas');
    expect(apiRequest).toHaveBeenCalledWith(
      `${NOTES_BASE}/apuntes/n1`,
      expect.objectContaining({ method: 'PATCH' }),
    );
  });

  it('test_ui_req_03_hierarchical_navigation_flow', async () => {
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes');
    const tree = await screen.findByTestId('apuntes-tree');
    expect(within(tree).getByText('Matemáticas')).toBeInTheDocument();
    expect(within(tree).getByText('Unidad 1')).toBeInTheDocument();
    await user.click(within(tree).getByRole('link', { name: 'Matemáticas' }));
    await screen.findByTestId('subject-notes-page');
    await screen.findByText('Unidad 1');
    expect(apiRequest).toHaveBeenCalledWith(`${NOTES_BASE}/materias/s1/apuntes`);
  });

  it('test_ui_req_04_search_flow', async () => {
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes/buscar');
    await screen.findByTestId('busqueda-form');
    await user.type(screen.getByLabelText('Término de búsqueda'), 'derivación');
    await user.click(screen.getByRole('button', { name: 'Buscar' }));
    await screen.findByText('Derivadas básicas');
    expect(screen.getByText(/Matemáticas/)).toBeInTheDocument();
    expect(screen.getByTestId('busqueda-resultados')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith(
      expect.stringContaining(`${NOTES_BASE}/buscar?q=`),
    );
    const input = screen.getByLabelText('Término de búsqueda');
    await user.clear(input);
    await user.type(input, 'sincoincidencias');
    await user.click(screen.getByRole('button', { name: 'Buscar' }));
    await screen.findByTestId('busqueda-vacia');
    expect(screen.getByText('No se encontraron apuntes')).toBeInTheDocument();
  });

  it('test_ui_req_05_search_form_flow', async () => {
    state.notes.push({
      id: 'n2',
      student_id: sessionStudent.student_id,
      titulo: 'Integrales',
      contenido: 'Reglas de integración.',
      materia_id: 's1',
      subdivision_id: 'd2',
      creado_en: '2026-01-02T00:00:00Z',
      actualizado_en: '2026-01-02T00:00:00Z',
    });
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes');
    await screen.findByText('Derivadas básicas');
    await user.type(screen.getByLabelText('Término de búsqueda'), 'deriv');
    await user.selectOptions(screen.getByLabelText('Materia'), 's1');
    await user.click(screen.getByRole('button', { name: 'Buscar' }));
    await waitFor(() => expect(screen.queryByText('Integrales')).not.toBeInTheDocument());
    expect(screen.getByText('Derivadas básicas')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith(
      expect.stringContaining(`${NOTES_BASE}/apuntes?`),
    );
  });

  it('test_ui_req_06_readonly_view_flow', async () => {
    renderAt('/espacio-personal/apuntes/n1');
    await screen.findByTestId('apunte-readonly');
    const readOnly = screen.getByTestId('apunte-readonly');
    expect(readOnly.textContent).toContain('Derivadas básicas');
    expect(screen.getByTestId('apunte-read-mode')).toBeInTheDocument();
    expect(screen.getByTestId('apunte-ubicacion')).toHaveTextContent('Matemáticas');
    expect(screen.getByTestId('apunte-ubicacion')).toHaveTextContent('Unidad 1');
    expect(readOnly.querySelectorAll('input, textarea, select')).toHaveLength(0);
  });

  it('test_ui_req_07_delete_flow', async () => {
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes');
    await screen.findByText('Derivadas básicas');
    await user.click(screen.getByRole('button', { name: 'Eliminar' }));
    await user.click(screen.getByRole('button', { name: 'Confirmar eliminación' }));
    await screen.findByText('No se encontraron apuntes');
    expect(screen.getByTestId('apuntes-empty')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith(
      `${NOTES_BASE}/apuntes/n1`,
      expect.objectContaining({ method: 'DELETE' }),
    );
  });

  it('test_ui_req_08_move_flow', async () => {
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes/n1');
    await screen.findByTestId('apunte-move');
    await waitFor(() =>
      expect(screen.getByRole('option', { name: 'Física' })).toBeInTheDocument(),
    );
    await user.selectOptions(screen.getByLabelText('Materia'), 's2');
    await waitFor(() =>
      expect(screen.getByRole('option', { name: 'Física 1' })).toBeInTheDocument(),
    );
    await user.selectOptions(screen.getByLabelText('Subdivisión'), 'd3');
    await user.click(screen.getByRole('button', { name: 'Reorganizar' }));
    await waitFor(() =>
      expect(screen.getByTestId('apunte-ubicacion')).toHaveTextContent('Física 1'),
    );
    expect(apiRequest).toHaveBeenCalledWith(
      `${NOTES_BASE}/apuntes/n1/ubicacion`,
      expect.objectContaining({ method: 'PATCH' }),
    );
  });

  it('test_ui_req_09_delete_subdivision_removes_notes_from_list', async () => {
    const user = userEvent.setup();
    const first = renderAt('/espacio-personal/estructura-academica/materias/s1');
    await screen.findByText('Unidad 1');
    await user.click(screen.getByRole('button', { name: 'Eliminar Unidad 1' }));
    await user.click(screen.getByRole('button', { name: 'Confirmar eliminación' }));
    await waitFor(() =>
      expect(apiRequest).toHaveBeenCalledWith(
        `${STRUCTURE_BASE}/subdivisions/d1`,
        expect.objectContaining({ method: 'DELETE' }),
      ),
    );
    first.unmount();
    renderAt('/espacio-personal/apuntes');
    await screen.findByTestId('apuntes-list');
    await waitFor(() =>
      expect(screen.getByText('No se encontraron apuntes')).toBeInTheDocument(),
    );
  });

  it('test_ui_req_10_foreign_note_detail_shows_permission_error', async () => {
    renderAt('/espacio-personal/apuntes/ajeno');
    const error = await screen.findByTestId('permission-error');
    expect(error).toHaveTextContent('No tienes permiso para acceder a estos datos');
  });

  it('test_ui_req_11_create_note_flow_uses_authenticated_identity', async () => {
    const user = userEvent.setup();
    renderAt('/espacio-personal/apuntes/nuevo');
    await screen.findByTestId('note-form');
    await user.type(screen.getByLabelText('Título'), 'Apunte con identidad');
    await user.type(screen.getByLabelText('Contenido'), 'Contenido seguro.');
    await waitFor(() =>
      expect(screen.getByRole('option', { name: 'Matemáticas' })).toBeInTheDocument(),
    );
    await user.selectOptions(screen.getByLabelText('Materia'), 's1');
    await waitFor(() =>
      expect(screen.getByRole('option', { name: 'Unidad 1' })).toBeInTheDocument(),
    );
    await user.selectOptions(screen.getByLabelText('Subdivisión'), 'd1');
    await user.click(screen.getByRole('button', { name: 'Guardar apunte' }));
    await screen.findByText('Apunte con identidad');
    const createCall = vi
      .mocked(apiRequest)
      .mock.calls.find(
        ([path, options]) =>
          path === `${NOTES_BASE}/apuntes` &&
          String((options as RequestInit | undefined)?.method || '').toUpperCase() === 'POST',
      );
    const payload = JSON.parse(String((createCall?.[1] as RequestInit).body));
    expect(payload.student_id).toBeUndefined();
    const created = state.notes.find((note) => note.titulo === 'Apunte con identidad');
    expect(created?.student_id).toBe(sessionStudent.student_id);
  });
});
