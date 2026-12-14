import React from 'react';
import { BrowserRouter, Navigate, Outlet, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './views/acceso_y_espacio_personal_del_estudiante/AuthContext';
import RegisterPage from './views/acceso_y_espacio_personal_del_estudiante/RegisterPage';
import LoginPage from './views/acceso_y_espacio_personal_del_estudiante/LoginPage';
import AppLayout from './views/acceso_y_espacio_personal_del_estudiante/AppLayout';
import SpacePage from './views/acceso_y_espacio_personal_del_estudiante/SpacePage';
import ProfilePage from './views/acceso_y_espacio_personal_del_estudiante/ProfilePage';
import PreferencesPage from './views/acceso_y_espacio_personal_del_estudiante/PreferencesPage';
import EstructuraAcademicaStructurePage from './views/estructura_acad_mica_materias_y_subdivisiones/StructurePage';
import EstructuraAcademicaSubjectDetailPage from './views/estructura_acad_mica_materias_y_subdivisiones/SubjectDetailPage';
import ApuntesNotesListPage from './views/apuntes_creaci_n_edici_n_y_consulta/NotesListPage';
import ApuntesNoteFormPage from './views/apuntes_creaci_n_edici_n_y_consulta/NoteFormPage';
import ApuntesNoteDetailPage from './views/apuntes_creaci_n_edici_n_y_consulta/NoteDetailPage';
import ApuntesSearchPage from './views/apuntes_creaci_n_edici_n_y_consulta/SearchPage';
import {
  SubjectNotesPage as ApuntesSubjectNotesPage,
  SubdivisionNotesPage as ApuntesSubdivisionNotesPage,
} from './views/apuntes_creaci_n_edici_n_y_consulta/HierarchyNotesPage';

function LoadingScreen() {
  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
      <div className="rounded-2xl border border-slate-200 bg-white px-6 py-4 text-sm text-slate-600 shadow-sm">
        Cargando sesión...
      </div>
    </div>
  );
}

function ProtectedRoute() {
  const { student, loading } = useAuth();
  if (loading) {
    return <LoadingScreen />;
  }
  if (!student) {
    return <Navigate to="/login" replace state={{ message: 'Debes iniciar sesión nuevamente' }} />;
  }
  return <Outlet />;
}

function RootRedirect() {
  const { student, loading } = useAuth();
  if (loading) {
    return <LoadingScreen />;
  }
  return <Navigate to={student ? '/espacio-personal' : '/login'} replace />;
}

export function AppRoutes() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/" element={<RootRedirect />} />
        <Route path="/registro" element={<RegisterPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route element={<ProtectedRoute />}>
          <Route element={<AppLayout />}>
            <Route path="/espacio-personal" element={<SpacePage />} />
            <Route path="/espacio-personal/perfil" element={<ProfilePage />} />
            <Route path="/espacio-personal/preferencias" element={<PreferencesPage />} />
            <Route
              path="/espacio-personal/estructura-academica"
              element={<EstructuraAcademicaStructurePage />}
            />
            <Route
              path="/espacio-personal/estructura-academica/materias/:materiaId"
              element={<EstructuraAcademicaSubjectDetailPage />}
            />
            <Route path="/espacio-personal/apuntes" element={<ApuntesNotesListPage />} />
            <Route path="/espacio-personal/apuntes/nuevo" element={<ApuntesNoteFormPage />} />
            <Route path="/espacio-personal/apuntes/buscar" element={<ApuntesSearchPage />} />
            <Route
              path="/espacio-personal/apuntes/materia/:materiaId"
              element={<ApuntesSubjectNotesPage />}
            />
            <Route
              path="/espacio-personal/apuntes/subdivision/:subdivisionId"
              element={<ApuntesSubdivisionNotesPage />}
            />
            <Route
              path="/espacio-personal/apuntes/:apunteId/editar"
              element={<ApuntesNoteFormPage />}
            />
            <Route
              path="/espacio-personal/apuntes/:apunteId"
              element={<ApuntesNoteDetailPage />}
            />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}
