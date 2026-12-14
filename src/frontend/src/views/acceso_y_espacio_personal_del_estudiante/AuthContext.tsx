import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { apiRequest } from '@/api/client';
import { MODULE_API, SessionStudent, StudentProfile } from './types';

interface AuthContextValue {
  student: SessionStudent | null;
  loading: boolean;
  login: (identifier: string, password: string) => Promise<SessionStudent>;
  register: (
    email: string,
    username: string,
    password: string,
    academicUnit: string,
    fullName?: string,
  ) => Promise<StudentProfile>;
  logout: () => Promise<void>;
  refresh: () => Promise<SessionStudent | null>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

interface AuthProviderProps {
  children: React.ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [student, setStudent] = useState<SessionStudent | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async (): Promise<SessionStudent | null> => {
    try {
      const session = await apiRequest<SessionStudent>(`${MODULE_API}/auth/sesion`);
      setStudent(session);
      return session;
    } catch (error) {
      const err = error as { status?: number };
      if (err?.status === 401 || err?.status === undefined) {
        setStudent(null);
        return null;
      }
      setStudent(null);
      return null;
    }
  }, []);

  useEffect(() => {
    let active = true;
    const bootstrap = async () => {
      try {
        const session = await apiRequest<SessionStudent>(`${MODULE_API}/auth/sesion`);
        if (active) {
          setStudent(session);
        }
      } catch {
        if (active) {
          setStudent(null);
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
  }, []);

  const login = useCallback(async (identifier: string, password: string): Promise<SessionStudent> => {
    const session = await apiRequest<SessionStudent>(`${MODULE_API}/auth/login`, {
      method: 'POST',
      body: JSON.stringify({ identifier, password }),
    });
    setStudent(session);
    return session;
  }, []);

  const register = useCallback(
    async (
      email: string,
      username: string,
      password: string,
      academicUnit: string,
      fullName?: string,
    ): Promise<StudentProfile> => {
      const body: Record<string, string> = {
        email,
        username,
        password,
        academic_unit: academicUnit,
      };
      if (fullName && fullName.trim()) {
        body.full_name = fullName.trim();
      }
      const created = await apiRequest<StudentProfile>(`${MODULE_API}/auth/register`, {
        method: 'POST',
        body: JSON.stringify(body),
      });
      return created;
    },
    [],
  );

  const logout = useCallback(async (): Promise<void> => {
    try {
      await apiRequest(`${MODULE_API}/auth/logout`, { method: 'POST' });
    } catch (error) {
      const status = (error as { status?: number })?.status;
      if (status !== 401) {
        throw error;
      }
    } finally {
      setStudent(null);
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ student, loading, login, register, logout, refresh }),
    [student, loading, login, register, logout, refresh],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth debe utilizarse dentro de AuthProvider');
  }
  return context;
}
