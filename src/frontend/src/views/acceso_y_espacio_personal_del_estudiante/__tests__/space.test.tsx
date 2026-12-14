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

const profile = {
  id: sessionStudent.student_id,
  email: sessionStudent.email,
  username: sessionStudent.username,
  academic_unit: sessionStudent.academic_unit,
  full_name: 'Ana García',
  user_type: 'estudiante',
  created_at: '2026-01-01T00:00:00Z',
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

beforeEach(() => {
  vi.mocked(apiRequest).mockReset();
});

describe('profile, preferences and space flows', () => {
  it('test_ui_req_04_profile_page_shows_own_data', async () => {
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/perfil`) {
        return profile;
      }
      throw new Error(`Unexpected call ${path}`);
    });

    renderAt('/espacio-personal/perfil');
    expect(await screen.findByTestId('profile-email')).toHaveValue('estudiante1@example.com');
    expect(screen.getByTestId('profile-username')).toHaveValue('estudiante_uno');
    expect(screen.getByTestId('profile-academic-unit')).toHaveValue('secundaria');
    expect(screen.getByTestId('profile-full-name')).toHaveValue('Ana García');
    expect(screen.getAllByText('estudiante1@example.com').length).toBeGreaterThan(0);
    expect(screen.getByTestId('perfil-correo-visible')).toHaveTextContent('estudiante1@example.com');
    expect(screen.queryByText('password_hash')).not.toBeInTheDocument();
  });

  it('test_ui_req_04_profile_unauthenticated_redirect', async () => {
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        throw apiError(401, 'Debe autenticarse');
      }
      throw new Error(`Unexpected call ${path}`);
    });
    renderAt('/espacio-personal/perfil');
    expect(await screen.findByTestId('login-identifier')).toBeInTheDocument();
    expect(await screen.findByText('Debes iniciar sesión nuevamente')).toBeInTheDocument();
  });

  it('test_ui_req_05_profile_form_update_flow', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/perfil` && method === 'GET') {
        return profile;
      }
      if (path === `${BASE}/perfil` && method === 'PATCH') {
        return {
          ...profile,
          full_name: 'Estudiante Uno Actualizado',
          academic_unit: 'Facultad de Ingeniería',
        };
      }
      throw new Error(`Unexpected call ${method} ${path}`);
    });

    renderAt('/espacio-personal/perfil');
    const fullName = await screen.findByTestId('profile-full-name');
    const academicUnit = screen.getByTestId('profile-academic-unit');
    expect(academicUnit.tagName).toBe('INPUT');
    await user.clear(fullName);
    await user.type(fullName, 'Estudiante Uno Actualizado');
    await user.clear(academicUnit);
    await user.type(academicUnit, 'Facultad de Ingeniería');
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));

    expect(await screen.findByText('Perfil actualizado correctamente')).toBeInTheDocument();
    const patchCall = vi.mocked(apiRequest).mock.calls.find(
      ([path, options]) => path === `${BASE}/perfil` && options?.method === 'PATCH',
    );
    expect(patchCall).toBeTruthy();
    expect(JSON.parse(String(patchCall?.[1]?.body))).toEqual({
      email: 'estudiante1@example.com',
      username: 'estudiante_uno',
      academic_unit: 'Facultad de Ingeniería',
      full_name: 'Estudiante Uno Actualizado',
    });
    expect(screen.getByTestId('profile-full-name')).toHaveValue('Estudiante Uno Actualizado');
    expect(screen.getByTestId('profile-academic-unit')).toHaveValue('Facultad de Ingeniería');
  });

  it('test_ui_req_05_profile_empty_academic_unit_accepted', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/perfil` && method === 'GET') {
        return profile;
      }
      if (path === `${BASE}/perfil` && method === 'PATCH') {
        return {
          ...profile,
          academic_unit: '',
        };
      }
      throw new Error(`Unexpected call ${method} ${path}`);
    });

    renderAt('/espacio-personal/perfil');
    const academicUnit = await screen.findByTestId('profile-academic-unit');
    expect(academicUnit).toHaveValue('secundaria');
    await user.clear(academicUnit);
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));

    expect(await screen.findByText('Perfil actualizado correctamente')).toBeInTheDocument();
    const patchCall = vi.mocked(apiRequest).mock.calls.find(
      ([path, options]) => path === `${BASE}/perfil` && options?.method === 'PATCH',
    );
    expect(patchCall).toBeTruthy();
    expect(JSON.parse(String(patchCall?.[1]?.body)).academic_unit).toBe('');
    expect(screen.getByTestId('profile-academic-unit')).toHaveValue('');
  });

  it('test_ui_req_05_profile_conflict_error', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/perfil` && method === 'GET') {
        return profile;
      }
      if (path === `${BASE}/perfil` && method === 'PATCH') {
        throw apiError(409, 'El correo ya está en uso');
      }
      throw new Error(`Unexpected call ${method} ${path}`);
    });

    renderAt('/espacio-personal/perfil');
    const email = await screen.findByTestId('profile-email');
    await user.clear(email);
    await user.type(email, 'otro@example.com');
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));

    expect(await screen.findByText('El correo ya está en uso')).toBeInTheDocument();
    expect(screen.getByTestId('perfil-mensaje')).toBeInTheDocument();
  });

  it('test_ui_req_06_preferences_theme_toggle_flow', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/preferencias` && method === 'GET') {
        return { theme: 'claro', language: 'es', note_format: 'markdown' };
      }
      if (path === `${BASE}/preferencias` && method === 'PATCH') {
        return { theme: 'oscuro', language: 'es', note_format: 'markdown' };
      }
      throw new Error(`Unexpected call ${method} ${path}`);
    });

    renderAt('/espacio-personal/preferencias');
    const tema = await screen.findByTestId('preferences-theme');
    await user.selectOptions(tema, 'oscuro');
    await user.selectOptions(screen.getByLabelText('Idioma'), 'es');
    await user.click(screen.getByRole('button', { name: 'Guardar preferencias' }));

    expect(await screen.findByText('Preferencias guardadas correctamente')).toBeInTheDocument();
    const patchCall = vi.mocked(apiRequest).mock.calls.find(
      ([path, options]) => path === `${BASE}/preferencias` && options?.method === 'PATCH',
    );
    expect(patchCall).toBeTruthy();
    expect(JSON.parse(String(patchCall?.[1]?.body))).toEqual({
      theme: 'oscuro',
      language: 'es',
      note_format: 'markdown',
    });
  });

  it('test_ui_req_06_preferences_theme_persists_on_reload', async () => {
    const user = userEvent.setup();
    let currentTheme = 'claro';
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/preferencias` && method === 'GET') {
        return { theme: currentTheme, language: 'es', note_format: 'markdown' };
      }
      if (path === `${BASE}/preferencias` && method === 'PATCH') {
        const body = JSON.parse(String(options?.body));
        currentTheme = body.theme;
        return { theme: currentTheme, language: 'es', note_format: 'markdown' };
      }
      throw new Error(`Unexpected call ${method} ${path}`);
    });

    const first = renderAt('/espacio-personal/preferencias');
    const tema = await screen.findByTestId('preferences-theme');
    await user.selectOptions(tema, 'oscuro');
    await user.click(screen.getByRole('button', { name: 'Guardar preferencias' }));
    expect(await screen.findByText('Preferencias guardadas correctamente')).toBeInTheDocument();
    first.unmount();

    renderAt('/espacio-personal/preferencias');
    const reloaded = await screen.findByTestId('preferences-theme');
    await waitFor(() => expect(reloaded).toHaveValue('oscuro'));
  });

  it('test_ui_req_06_preferences_invalid_value_error', async () => {
    const user = userEvent.setup();
    vi.mocked(apiRequest).mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path === `${BASE}/auth/sesion`) {
        return sessionStudent;
      }
      if (path === `${BASE}/preferencias` && method === 'GET') {
        return { theme: 'claro', language: 'es', note_format: 'markdown' };
      }
      if (path === `${BASE}/preferencias` && method === 'PATCH') {
        throw apiError(422, 'El valor no es válido');
      }
      throw new Error(`Unexpected call ${method} ${path}`);
    });

    renderAt('/espacio-personal/preferencias');
    await screen.findByTestId('preferences-theme');
    await user.click(screen.getByRole('button', { name: 'Guardar preferencias' }));
    expect(await screen.findByText('El valor no es válido')).toBeInTheDocument();
    expect(screen.getByTestId('pref-guardar')).toBeInTheDocument();
  });

  it('test_ui_req_07_space_isolation_flow', async () => {
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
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

    renderAt('/espacio-personal');
    expect(await screen.findByTestId('espacio-personal-titulo')).toBeInTheDocument();
    expect(await screen.findByTestId('space-header')).toBeInTheDocument();
    expect(await screen.findByTestId('espacio-panel')).toBeInTheDocument();
    expect(screen.getByTestId('espacio-vacio')).toBeInTheDocument();
    expect(screen.getAllByText('estudiante1@example.com').length).toBeGreaterThan(0);
    expect(screen.queryByText('estudiante2@example.com')).not.toBeInTheDocument();

    const calledPaths = vi.mocked(apiRequest).mock.calls.map(([path]) => path);
    expect(calledPaths).toContain(`${BASE}/espacio`);
    expect(calledPaths.every((path) => !path.includes('estudiante2'))).toBe(true);
    expect(calledPaths.every((path) => !/espacio\/[0-9a-f-]{36}/i.test(path))).toBe(true);
  });

  it('test_ui_req_07_space_unauthenticated_redirect', async () => {
    vi.mocked(apiRequest).mockImplementation(async (path: string) => {
      if (path === `${BASE}/auth/sesion`) {
        throw apiError(401, 'Debe autenticarse');
      }
      throw new Error(`Unexpected call ${path}`);
    });
    renderAt('/espacio-personal');
    expect(await screen.findByTestId('login-identifier')).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText('Debes iniciar sesión nuevamente')).toBeInTheDocument();
    });
  });
});
