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

const STRUCTURE_BASE = '/api/estructura_acad_mica_materias_y_subdivisiones';
const AUTH_BASE = '/acceso_y_espacio_personal_del_estudiante';

const sessionStudent = {
  student_id: '11111111-1111-1111-1111-111111111111',
  email: 'ana.estudiante@example.com',
  username: 'ana_estudiante',
  academic_unit: 'Universidad Nacional',
  full_name: 'Ana Estudiante',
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

interface FakeState {
  subjects: FakeSubject[];
  subdivisions: FakeSubdivision[];
}

function apiError(status: number, detail: string) {
  const error = new Error(detail) as Error & { status: number };
  error.status = status;
  return error;
}

function buildTree(items: FakeSubdivision[], parentId: string | null = null): any[] {
  return items
    .filter((item) => item.padre_id === parentId)
    .sort((a, b) => a.orden - b.orden || a.id.localeCompare(b.id))
    .map((item) => ({ ...item, children: buildTree(items, item.id) }));
}

function subjectDetail(state: FakeState, subject: FakeSubject) {
  return {
    ...subject,
    subdivisions: buildTree(
      state.subdivisions.filter((item) => item.materia_id === subject.id),
    ),
  };
}

function createApiMock(state: FakeState) {
  return async (path: string, options: RequestInit = {}) => {
    const method = String(options.method || 'GET').toUpperCase();
    const body = options.body ? JSON.parse(String(options.body)) : undefined;
    if (path === `${AUTH_BASE}/auth/sesion`) {
      return sessionStudent;
    }
    if (path === `${AUTH_BASE}/preferencias`) {
      return { theme: 'claro', language: 'es', note_format: 'markdown' };
    }
    if (!path.startsWith(STRUCTURE_BASE)) {
      throw new Error(`Unexpected call ${method} ${path}`);
    }
    const rest = path.slice(STRUCTURE_BASE.length);
    if (rest === '/structure' && method === 'GET') {
      return [...state.subjects]
        .sort((a, b) => a.orden - b.orden || a.id.localeCompare(b.id))
        .map((subject) => subjectDetail(state, subject));
    }
    if (rest === '/materias' && method === 'GET') {
      return [...state.subjects].sort((a, b) => a.orden - b.orden);
    }
    if (rest === '/materias' && method === 'POST') {
      const name = String(body?.nombre || '').trim();
      if (!name) {
        throw apiError(422, 'El nombre de la materia es obligatorio');
      }
      const created: FakeSubject = {
        id: `s${state.subjects.length + 1}`,
        student_id: sessionStudent.student_id,
        nombre: name,
        criterio_subdivision: null,
        orden: state.subjects.length,
        creada_en: '2026-01-01T00:00:00Z',
      };
      state.subjects.push(created);
      return created;
    }
    const criterionMatch = rest.match(/^\/materias\/([^/]+)\/criterio$/);
    if (criterionMatch && method === 'PATCH') {
      const subject = state.subjects.find((item) => item.id === criterionMatch[1]);
      if (!subject) {
        throw apiError(404, 'La materia no existe');
      }
      const criterion = String(body?.criterio_subdivision || '').trim();
      if (!criterion) {
        throw apiError(422, 'El criterio de subdivisión es obligatorio');
      }
      subject.criterio_subdivision = criterion;
      return subject;
    }
    const subdivisionsMatch = rest.match(/^\/materias\/([^/]+)\/subdivisiones$/);
    if (subdivisionsMatch) {
      const subject = state.subjects.find((item) => item.id === subdivisionsMatch[1]);
      if (!subject) {
        throw apiError(404, 'La materia no existe');
      }
      if (method === 'GET') {
        return buildTree(state.subdivisions.filter((item) => item.materia_id === subject.id));
      }
      if (method === 'POST') {
        const name = String(body?.nombre || '').trim();
        if (!name) {
          throw apiError(422, 'El nombre de la subdivisión es obligatorio');
        }
        const parentId = body?.padre_id || null;
        const siblings = state.subdivisions.filter(
          (item) => item.materia_id === subject.id && item.padre_id === parentId,
        );
        const created: FakeSubdivision = {
          id: `d${state.subdivisions.length + 1}`,
          nombre: name,
          materia_id: subject.id,
          padre_id: parentId,
          orden: siblings.length,
        };
        state.subdivisions.push(created);
        return created;
      }
    }
    if (rest === '/subjects/reorder' && method === 'PUT') {
      const ids: string[] = body?.ids || [];
      ids.forEach((id, index) => {
        const subject = state.subjects.find((item) => item.id === id);
        if (subject) {
          subject.orden = index;
        }
      });
      return state.subjects;
    }
    if (rest === '/subdivisions/reorder' && method === 'PUT') {
      const ids: string[] = body?.ids || [];
      ids.forEach((id, index) => {
        const item = state.subdivisions.find((sub) => sub.id === id);
        if (item) {
          item.orden = index;
        }
      });
      return state.subdivisions;
    }
    const subjectMatch = rest.match(/^\/subjects\/([^/]+)$/);
    if (subjectMatch) {
      const subject = state.subjects.find((item) => item.id === subjectMatch[1]);
      if (!subject) {
        throw apiError(404, 'La materia no existe');
      }
      if (method === 'GET') {
        return subjectDetail(state, subject);
      }
      if (method === 'PATCH') {
        if (body && 'nombre' in body) {
          const name = String(body.nombre || '').trim();
          if (!name) {
            throw apiError(422, 'El nombre es obligatorio');
          }
          subject.nombre = name;
        }
        if (body && 'criterio_subdivision' in body) {
          subject.criterio_subdivision = body.criterio_subdivision;
        }
        return subject;
      }
      if (method === 'DELETE') {
        state.subjects = state.subjects.filter((item) => item.id !== subject.id);
        state.subdivisions = state.subdivisions.filter((item) => item.materia_id !== subject.id);
        return undefined;
      }
    }
    const subdivisionMatch = rest.match(/^\/subdivisions\/([^/]+)$/);
    if (subdivisionMatch) {
      const subdivision = state.subdivisions.find((item) => item.id === subdivisionMatch[1]);
      if (!subdivision) {
        throw apiError(404, 'La subdivisión no existe');
      }
      if (method === 'PATCH') {
        const name = String(body?.nombre || '').trim();
        if (!name) {
          throw apiError(422, 'El nombre es obligatorio');
        }
        subdivision.nombre = name;
        return subdivision;
      }
      if (method === 'DELETE') {
        const toDelete = new Set<string>([subdivision.id]);
        let changed = true;
        while (changed) {
          changed = false;
          for (const item of state.subdivisions) {
            if (item.padre_id && toDelete.has(item.padre_id) && !toDelete.has(item.id)) {
              toDelete.add(item.id);
              changed = true;
            }
          }
        }
        state.subdivisions = state.subdivisions.filter((item) => !toDelete.has(item.id));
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
        criterio_subdivision: null,
        orden: 0,
        creada_en: '2026-01-01T00:00:00Z',
      },
      {
        id: 's2',
        student_id: sessionStudent.student_id,
        nombre: 'Historia',
        criterio_subdivision: null,
        orden: 1,
        creada_en: '2026-01-02T00:00:00Z',
      },
    ],
    subdivisions: [],
  };
}

let state: FakeState;

beforeEach(() => {
  vi.mocked(apiRequest).mockReset();
  state = { subjects: [], subdivisions: [] };
  vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
});

const STRUCTURE_ROUTE = '/espacio-personal/estructura-academica';
const DETAIL_ROUTE = '/espacio-personal/estructura-academica/materias/s1';

describe('estructura académica UI', () => {
  it('test_ui_req_01_crear_materia_flow', async () => {
    const user = userEvent.setup();
    renderAt(STRUCTURE_ROUTE);
    await screen.findByTestId('structure-empty-state');
    await user.type(screen.getByLabelText('Nombre de la materia'), 'Matemáticas');
    await user.click(screen.getByRole('button', { name: 'Crear materia' }));
    await screen.findByText('Matemáticas');
    expect(screen.getAllByTestId('materia-item')).toHaveLength(1);
    expect(apiRequest).toHaveBeenCalledWith(
      `${STRUCTURE_BASE}/materias`,
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_02_definir_criterio_flow', async () => {
    state = seedState();
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(DETAIL_ROUTE);
    await screen.findByTestId('subject-detail');
    await user.selectOptions(screen.getByLabelText('Criterio de subdivisión'), 'capitulos');
    await user.click(screen.getByRole('button', { name: 'Guardar criterio' }));
    await screen.findByText('Capítulos');
    expect(apiRequest).toHaveBeenCalledWith(
      `${STRUCTURE_BASE}/materias/s1/criterio`,
      expect.objectContaining({ method: 'PATCH' }),
    );
  });

  it('test_ui_req_03_crear_subdivision_flow', async () => {
    state = seedState();
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(DETAIL_ROUTE);
    await screen.findByTestId('subject-detail');
    await user.type(screen.getByLabelText('Nombre de la subdivisión'), 'Capítulo 1');
    await user.click(screen.getByRole('button', { name: 'Crear subdivisión' }));
    await screen.findByText('Capítulo 1');
    expect(apiRequest).toHaveBeenCalledWith(
      `${STRUCTURE_BASE}/materias/s1/subdivisiones`,
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_04_crear_jerarquia_flow', async () => {
    state = seedState();
    state.subdivisions = [
      { id: 'd1', nombre: 'Capítulo 1', materia_id: 's1', padre_id: null, orden: 0 },
    ];
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(DETAIL_ROUTE);
    await screen.findByText('Capítulo 1');
    await user.click(screen.getByRole('button', { name: 'Agregar subdivisión en Capítulo 1' }));
    await user.type(screen.getByLabelText('Nombre de la subdivisión'), 'Unidad 1.1');
    await user.click(screen.getByRole('button', { name: 'Crear subdivisión' }));
    await screen.findByText('Unidad 1.1');
    const tree = screen.getByTestId('subdivisiones-list');
    expect(within(tree).getByText('Capítulo 1')).toBeInTheDocument();
    expect(within(tree).getByText('Unidad 1.1')).toBeInTheDocument();
  });

  it('test_ui_req_05_rename_flow', async () => {
    state = seedState();
    state.subdivisions = [
      { id: 'd1', nombre: 'Capítulo 1', materia_id: 's1', padre_id: null, orden: 0 },
    ];
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(DETAIL_ROUTE);
    await screen.findByText('Capítulo 1');
    await user.click(screen.getByRole('button', { name: 'Renombrar Capítulo 1' }));
    await user.clear(screen.getByLabelText('Nuevo nombre'));
    await user.type(screen.getByLabelText('Nuevo nombre'), 'Capítulo 1 Básico');
    await user.click(screen.getByRole('button', { name: 'Guardar nombre' }));
    await screen.findByText('Capítulo 1 Básico');
    expect(apiRequest).toHaveBeenCalledWith(
      `${STRUCTURE_BASE}/subdivisions/d1`,
      expect.objectContaining({ method: 'PATCH' }),
    );
  });

  it('test_ui_req_06_edit_flow', async () => {
    state = seedState();
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(STRUCTURE_ROUTE);
    await screen.findByText('Matemáticas');
    await user.click(screen.getByRole('button', { name: 'Editar Matemáticas' }));
    await user.clear(screen.getByLabelText('Nombre'));
    await user.type(screen.getByLabelText('Nombre'), 'Matemáticas Avanzadas');
    await user.type(screen.getByLabelText('Criterio de subdivisión'), 'unidades');
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));
    await screen.findByText('Matemáticas Avanzadas');
    expect(apiRequest).toHaveBeenCalledWith(
      `${STRUCTURE_BASE}/subjects/s1`,
      expect.objectContaining({ method: 'PATCH' }),
    );
  });

  it('test_ui_req_07_reorder_flow', async () => {
    state = seedState();
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    const first = renderAt(STRUCTURE_ROUTE);
    await screen.findByText('Historia');
    await user.click(screen.getByRole('button', { name: 'Mover Historia arriba' }));
    await waitFor(() => {
      expect(apiRequest).toHaveBeenCalledWith(
        `${STRUCTURE_BASE}/subjects/reorder`,
        expect.objectContaining({ method: 'PUT' }),
      );
    });
    const reorderCall = vi
      .mocked(apiRequest)
      .mock.calls.find(([path]) => path === `${STRUCTURE_BASE}/subjects/reorder`);
    expect(JSON.parse(String(reorderCall?.[1]?.body))).toEqual({ ids: ['s2', 's1'] });
    first.unmount();

    state.subdivisions = [
      { id: 'd1', nombre: 'Uno', materia_id: 's1', padre_id: null, orden: 0 },
      { id: 'd2', nombre: 'Dos', materia_id: 's1', padre_id: null, orden: 1 },
    ];
    renderAt(DETAIL_ROUTE);
    await screen.findByText('Dos');
    await user.click(screen.getByRole('button', { name: 'Mover Dos arriba' }));
    await waitFor(() => {
      expect(apiRequest).toHaveBeenCalledWith(
        `${STRUCTURE_BASE}/subdivisions/reorder`,
        expect.objectContaining({ method: 'PUT' }),
      );
    });
  });

  it('test_ui_req_08_delete_flow', async () => {
    state = seedState();
    state.subdivisions = [
      { id: 'd1', nombre: 'Capítulo 1', materia_id: 's1', padre_id: null, orden: 0 },
      { id: 'd2', nombre: 'Unidad 1.1', materia_id: 's1', padre_id: 'd1', orden: 0 },
    ];
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(DETAIL_ROUTE);
    await screen.findByText('Capítulo 1');
    await user.click(screen.getByRole('button', { name: 'Eliminar Capítulo 1' }));
    await user.click(screen.getByRole('button', { name: 'Confirmar eliminación' }));
    await screen.findByText('No hay subdivisiones');
    expect(apiRequest).toHaveBeenCalledWith(
      `${STRUCTURE_BASE}/subdivisions/d1`,
      expect.objectContaining({ method: 'DELETE' }),
    );
  });

  it('test_ui_req_09_delete_subject_flow', async () => {
    state = seedState();
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(STRUCTURE_ROUTE);
    await screen.findByText('Matemáticas');
    await user.click(screen.getByRole('button', { name: 'Eliminar materia Matemáticas' }));
    await user.click(screen.getByRole('button', { name: 'Confirmar eliminación' }));
    await screen.findByTestId('subject-deleted-message');
    expect(screen.queryByText('Matemáticas')).not.toBeInTheDocument();
    expect(screen.getByText('Historia')).toBeInTheDocument();
  });

  it('test_ui_req_10_structure_list_and_detail_flow', async () => {
    state = seedState();
    state.subdivisions = [
      { id: 'd1', nombre: 'Capítulo 1', materia_id: 's1', padre_id: null, orden: 0 },
    ];
    vi.mocked(apiRequest).mockImplementation(createApiMock(state) as any);
    const user = userEvent.setup();
    renderAt(STRUCTURE_ROUTE);
    await screen.findByTestId('academic-structure-list');
    expect(screen.getByTestId('academic-structure-list')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Abrir materia Matemáticas' }));
    await screen.findByTestId('subject-detail');
    expect(screen.getByTestId('subject-detail')).toBeInTheDocument();
    expect(screen.getByText('Capítulo 1')).toBeInTheDocument();
  });

  it('test_ui_req_11_permission_error_display_flow', async () => {
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${AUTH_BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${AUTH_BASE}/preferencias`) {
        return { theme: 'claro', language: 'es', note_format: 'markdown' };
      }
      throw apiError(403, 'No tienes permiso para acceder a esos datos');
    });
    renderAt(STRUCTURE_ROUTE);
    const error = await screen.findByTestId('permission-error');
    expect(error).toHaveTextContent('No tienes permiso para acceder a esos datos');
  });

  it('test_ui_req_12_create_subject_and_subdivision_flow', async () => {
    const user = userEvent.setup();
    const first = renderAt(STRUCTURE_ROUTE);
    await screen.findByTestId('structure-empty-state');
    await user.type(screen.getByLabelText('Nombre de la materia'), 'Física');
    await user.click(screen.getByRole('button', { name: 'Crear materia' }));
    await screen.findByText('Física');
    await user.click(screen.getByRole('button', { name: 'Abrir materia Física' }));
    await screen.findByTestId('subject-detail');
    await user.type(screen.getByLabelText('Nombre de la subdivisión'), 'Unidad 1');
    await user.click(screen.getByRole('button', { name: 'Crear subdivisión' }));
    await screen.findByText('Unidad 1');
    first.unmount();

    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${AUTH_BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${AUTH_BASE}/preferencias`) {
        return { theme: 'claro', language: 'es', note_format: 'markdown' };
      }
      throw apiError(401, 'Debes autenticarte para realizar esta operación');
    });
    renderAt(STRUCTURE_ROUTE);
    const authMessage = await screen.findByTestId('auth-required-message');
    expect(authMessage).toBeInTheDocument();
  });
});
