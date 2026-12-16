import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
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

const BASE = '/acceso_y_espacio_personal_del_estudiante';

const sessionStudent = {
  student_id: '11111111-1111-1111-1111-111111111111',
  email: 'estudiante1@example.com',
  username: 'estudiante_uno',
  academic_unit: 'secundaria',
  full_name: 'Ana García',
  user_type: 'estudiante',
  expires_at: '2030-01-01T00:00:00Z',
};

const spaceSummary = {
  student_id: sessionStudent.student_id,
  email: sessionStudent.email,
  username: sessionStudent.username,
  academic_unit: sessionStudent.academic_unit,
  full_name: sessionStudent.full_name,
  user_type: 'estudiante',
  preferences: { theme: 'claro', language: 'es', note_format: 'markdown' },
  counts: { materias: 0, subdivisiones: 0, apuntes: 0 },
  materias: 0,
  subdivisiones: 0,
  apuntes: 0,
};

const profile = {
  id: sessionStudent.student_id,
  email: sessionStudent.email,
  username: sessionStudent.username,
  academic_unit: sessionStudent.academic_unit,
  full_name: sessionStudent.full_name,
  user_type: 'estudiante',
  created_at: '2026-01-01T00:00:00Z',
};

function apiError(status: number, detail: string) {
  const error = new Error(detail) as Error & { status: number };
  error.status = status;
  return error;
}

function renderAt(entry: string) {
  return render(
    <MemoryRouter initialEntries={[entry]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

function mockEmptySession() {
  return Promise.reject(apiError(401, 'Debe autenticarse'));
}

beforeEach(() => {
  vi.mocked(apiRequest).mockReset();
});

describe('authentication flows', () => {
  it('test_ui_req_01_register_flow', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/register`) {
        return profile;
      }
      if (path === `${BASE}/auth/login`) {
        return sessionStudent;
      }
      if (path === `${BASE}/espacio`) {
        return spaceSummary;
      }
      if (path === `${BASE}/perfil`) {
        return profile;
      }
      throw new Error(`Unexpected call ${path} ${options?.method || 'GET'}`);
    });

    renderAt('/registro');
    expect(screen.getByTestId('register-email')).toBeInTheDocument();
    expect(screen.getByTestId('register-username')).toBeInTheDocument();
    expect(screen.getByTestId('register-password')).toBeInTheDocument();
    expect(screen.getByTestId('register-academic-unit')).toBeInTheDocument();

    await user.type(screen.getByLabelText('Correo electrónico'), 'estudiante1@example.com');
    await user.type(screen.getByLabelText('Nombre de usuario'), 'estudiante_uno');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.type(screen.getByTestId('register-academic-unit'), 'secundaria');
    await user.click(screen.getByRole('button', { name: 'Crear cuenta' }));

    expect(await screen.findByTestId('espacio-personal-titulo')).toBeInTheDocument();
    const registerCall = vi.mocked(apiRequest).mock.calls.find(([path]) => path === `${BASE}/auth/register`);
    expect(registerCall).toBeTruthy();
    expect(registerCall?.[1]?.method).toBe('POST');
    const body = JSON.parse(String(registerCall?.[1]?.body));
    expect(body).toEqual({
      email: 'estudiante1@example.com',
      username: 'estudiante_uno',
      password: 'ClaveSegura123',
      academic_unit: 'secundaria',
    });
  });

  it('test_ui_req_01_register_form_free_text_academic_unit', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/register`) {
        return profile;
      }
      throw new Error(`Unexpected call ${path} ${options?.method || 'GET'}`);
    });

    renderAt('/registro');
    const academicUnit = screen.getByTestId('register-academic-unit');
    expect(academicUnit.tagName).toBe('INPUT');

    await user.type(screen.getByLabelText('Correo electrónico'), 'facultad@example.com');
    await user.type(screen.getByLabelText('Nombre de usuario'), 'estudiante_facultad');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.type(academicUnit, 'Facultad de Ingeniería');
    await user.click(screen.getByRole('button', { name: 'Crear cuenta' }));

    expect(await screen.findByTestId('login-identifier')).toBeInTheDocument();
    const registerCall = vi.mocked(apiRequest).mock.calls.find(([path]) => path === `${BASE}/auth/register`);
    expect(registerCall).toBeTruthy();
    const body = JSON.parse(String(registerCall?.[1]?.body));
    expect(body.academic_unit).toBe('Facultad de Ingeniería');
  });

  it('test_ui_req_01_register_blank_academic_unit_accepted', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/register`) {
        return profile;
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/registro');
    await user.type(screen.getByLabelText('Correo electrónico'), 'sinunidad@example.com');
    await user.type(screen.getByLabelText('Nombre de usuario'), 'estudiante_sin_unidad');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.click(screen.getByRole('button', { name: 'Crear cuenta' }));

    expect(await screen.findByTestId('login-identifier')).toBeInTheDocument();
    const registerCall = vi.mocked(apiRequest).mock.calls.find(([path]) => path === `${BASE}/auth/register`);
    expect(registerCall).toBeTruthy();
    const body = JSON.parse(String(registerCall?.[1]?.body));
    expect(body.academic_unit).toBe('');
  });

  it('test_ui_req_01_register_flow_duplicate_email_error', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/register`) {
        throw apiError(409, 'El correo ya está en uso');
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/registro');
    await user.type(screen.getByLabelText('Correo electrónico'), 'duplicado@example.com');
    await user.type(screen.getByLabelText('Nombre de usuario'), 'usuario_duplicado');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.type(screen.getByTestId('register-academic-unit'), 'secundaria');
    await user.click(screen.getByRole('button', { name: 'Crear cuenta' }));

    expect(await screen.findByText('El correo ya está en uso')).toBeInTheDocument();
  });

  it('test_ui_req_01_register_duplicate_username_error', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/register`) {
        throw apiError(409, 'El nombre de usuario ya está en uso');
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/registro');
    await user.type(screen.getByLabelText('Correo electrónico'), 'nuevo@example.com');
    await user.type(screen.getByLabelText('Nombre de usuario'), 'estudiante_uno');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.type(screen.getByTestId('register-academic-unit'), 'secundaria');
    await user.click(screen.getByRole('button', { name: 'Crear cuenta' }));

    expect(await screen.findByText('El nombre de usuario ya está en uso')).toBeInTheDocument();
  });

  it('test_ui_req_01_register_client_validation', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async () => mockEmptySession());
    renderAt('/registro');
    await user.type(screen.getByLabelText('Correo electrónico'), 'correo-malo');
    await user.type(screen.getByLabelText('Nombre de usuario'), 'ab');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.type(screen.getByTestId('register-academic-unit'), 'secundaria');
    await user.click(screen.getByRole('button', { name: 'Crear cuenta' }));
    expect(await screen.findByTestId('register-error')).toHaveTextContent('El correo no es válido');
    expect(vi.mocked(apiRequest).mock.calls.some(([path]) => path === `${BASE}/auth/register`)).toBe(false);
  });

  it('test_ui_req_01_register_invalid_username', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async () => mockEmptySession());
    renderAt('/registro');
    await user.type(screen.getByLabelText('Correo electrónico'), 'valido@example.com');
    await user.type(screen.getByLabelText('Nombre de usuario'), 'ab');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.type(screen.getByTestId('register-academic-unit'), 'secundaria');
    await user.click(screen.getByRole('button', { name: 'Crear cuenta' }));
    expect(await screen.findByTestId('register-error')).toHaveTextContent('El nombre de usuario no es válido');
    expect(vi.mocked(apiRequest).mock.calls.some(([path]) => path === `${BASE}/auth/register`)).toBe(false);
  });

  it('test_ui_req_02_login_flow', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/login`) {
        return sessionStudent;
      }
      if (path === `${BASE}/espacio`) {
        return spaceSummary;
      }
      if (path === `${BASE}/perfil`) {
        return profile;
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/login');
    await user.type(screen.getByLabelText('Correo o nombre de usuario'), 'estudiante1@example.com');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.click(screen.getByRole('button', { name: 'Iniciar sesión' }));

    expect(await screen.findByTestId('espacio-personal-titulo')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith(
      `${BASE}/auth/login`,
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_02_login_with_username', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/login`) {
        return sessionStudent;
      }
      if (path === `${BASE}/espacio`) {
        return spaceSummary;
      }
      if (path === `${BASE}/perfil`) {
        return profile;
      }
      throw new Error(`Unexpected call ${path} ${options?.method || 'GET'}`);
    });

    renderAt('/login');
    await user.type(screen.getByTestId('login-identifier'), 'estudiante_uno');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.click(screen.getByRole('button', { name: 'Iniciar sesión' }));

    expect(await screen.findByTestId('espacio-personal-titulo')).toBeInTheDocument();
    const loginCall = vi.mocked(apiRequest).mock.calls.find(([path]) => path === `${BASE}/auth/login`);
    expect(JSON.parse(String(loginCall?.[1]?.body))).toEqual({
      identifier: 'estudiante_uno',
      password: 'ClaveSegura123',
    });
  });

  it('test_ui_req_02_login_flow_invalid_credentials_error', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/login`) {
        throw apiError(401, 'Las credenciales no son válidas');
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/login');
    await user.type(screen.getByLabelText('Correo o nombre de usuario'), 'malo@example.com');
    await user.type(screen.getByLabelText('Contraseña'), 'Incorrecta123');
    await user.click(screen.getByRole('button', { name: 'Iniciar sesión' }));

    expect(await screen.findByText('Credenciales no válidas')).toBeInTheDocument();
  });

  it('test_ui_req_02_login_empty_fields', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async () => mockEmptySession());
    renderAt('/login');
    await user.click(screen.getByRole('button', { name: 'Iniciar sesión' }));
    expect(await screen.findByText('El identificador y la contraseña son obligatorios')).toBeInTheDocument();
  });

  it('test_ui_req_03_logout_flow', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/auth/logout`) {
        return undefined;
      }
      if (path === `${BASE}/espacio`) {
        return spaceSummary;
      }
      if (path === `${BASE}/perfil`) {
        return profile;
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/espacio-personal');
    expect(await screen.findByTestId('espacio-personal-titulo')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Cerrar sesión' }));

    expect(await screen.findByTestId('login-identifier')).toBeInTheDocument();
    expect(apiRequest).toHaveBeenCalledWith(`${BASE}/auth/logout`, expect.objectContaining({ method: 'POST' }));
  });

  it('test_ui_req_03_protected_route_redirects_with_message', async () => {
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return mockEmptySession();
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/espacio-personal');
    expect(await screen.findByTestId('login-identifier')).toBeInTheDocument();
    expect(await screen.findByText('Debes iniciar sesión nuevamente')).toBeInTheDocument();
  });

  it('test_ui_req_08_session_identity_flow', async () => {
    const user = userEvent.setup();
    let authenticated = false;
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path === `${BASE}/auth/sesion`) {
        if (authenticated) {
          return sessionStudent;
        }
        return mockEmptySession();
      }
      if (path === `${BASE}/auth/login` && method === 'POST') {
        authenticated = true;
        return sessionStudent;
      }
      if (path === `${BASE}/auth/logout` && method === 'POST') {
        authenticated = false;
        return undefined;
      }
      if (path === `${BASE}/espacio`) {
        return spaceSummary;
      }
      if (path === `${BASE}/perfil`) {
        return profile;
      }
      throw new Error(`Unexpected call ${method} ${path}`);
    });

    renderAt('/login');
    await user.type(screen.getByLabelText('Correo o nombre de usuario'), 'estudiante1@example.com');
    await user.type(screen.getByLabelText('Contraseña'), 'ClaveSegura123');
    await user.click(screen.getByRole('button', { name: 'Iniciar sesión' }));
    expect(await screen.findByTestId('espacio-personal-titulo')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Cerrar sesión' }));
    expect(await screen.findByTestId('login-identifier')).toBeInTheDocument();
    await waitFor(() => {
      expect(apiRequest).toHaveBeenCalledWith(`${BASE}/auth/logout`, expect.objectContaining({ method: 'POST' }));
    });
  });
});
