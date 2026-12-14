import { apiRequest } from '@/api/client';

export const MODULE_API = '/api/estructura_acad_mica_materias_y_subdivisiones';

export interface Subject {
  id: string;
  student_id?: string;
  nombre: string;
  criterio_subdivision: string | null;
  orden: number;
  creada_en: string;
}

export interface SubdivisionNode {
  id: string;
  nombre: string;
  materia_id: string;
  padre_id: string | null;
  orden: number;
  children: SubdivisionNode[];
}

export interface SubjectDetail extends Subject {
  subdivisions: SubdivisionNode[];
}

export interface SubjectUpdatePayload {
  nombre?: string;
  criterio_subdivision?: string | null;
}

export interface SubdivisionCreatePayload {
  nombre: string;
  padre_id?: string | null;
}

export const CRITERION_OPTIONS = [
  { value: 'capitulos', label: 'Capítulos' },
  { value: 'unidades', label: 'Unidades' },
  { value: 'meses', label: 'Meses' },
  { value: 'subtemas', label: 'Subtemas' },
];

export function criterionLabel(value: string | null | undefined): string {
  if (!value) {
    return 'Sin criterio';
  }
  const found = CRITERION_OPTIONS.find((option) => option.value === value);
  return found ? found.label : value;
}

export function listSubjects(): Promise<Subject[]> {
  return apiRequest<Subject[]>(`${MODULE_API}/materias`);
}

export function createSubject(nombre: string): Promise<Subject> {
  return apiRequest<Subject>(`${MODULE_API}/materias`, {
    method: 'POST',
    body: JSON.stringify({ nombre }),
  });
}

export function updateCriterion(id: string, criterio: string): Promise<Subject> {
  return apiRequest<Subject>(`${MODULE_API}/materias/${id}/criterio`, {
    method: 'PATCH',
    body: JSON.stringify({ criterio_subdivision: criterio }),
  });
}

export function updateSubject(id: string, payload: SubjectUpdatePayload): Promise<Subject> {
  return apiRequest<Subject>(`${MODULE_API}/subjects/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  });
}

export function deleteSubject(id: string): Promise<void> {
  return apiRequest<void>(`${MODULE_API}/subjects/${id}`, {
    method: 'DELETE',
  });
}

export function reorderSubjects(ids: string[]): Promise<Subject[]> {
  return apiRequest<Subject[]>(`${MODULE_API}/subjects/reorder`, {
    method: 'PUT',
    body: JSON.stringify({ ids }),
  });
}

export function getStructure(): Promise<SubjectDetail[]> {
  return apiRequest<SubjectDetail[]>(`${MODULE_API}/structure`);
}

export function getSubjectDetail(id: string): Promise<SubjectDetail> {
  return apiRequest<SubjectDetail>(`${MODULE_API}/subjects/${id}`);
}

export function createSubdivision(
  subjectId: string,
  payload: SubdivisionCreatePayload,
): Promise<SubdivisionNode> {
  return apiRequest<SubdivisionNode>(`${MODULE_API}/materias/${subjectId}/subdivisiones`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function listSubdivisions(subjectId: string): Promise<SubdivisionNode[]> {
  return apiRequest<SubdivisionNode[]>(`${MODULE_API}/materias/${subjectId}/subdivisiones`);
}

export function updateSubdivision(id: string, nombre: string): Promise<SubdivisionNode> {
  return apiRequest<SubdivisionNode>(`${MODULE_API}/subdivisions/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ nombre }),
  });
}

export function deleteSubdivision(id: string): Promise<void> {
  return apiRequest<void>(`${MODULE_API}/subdivisions/${id}`, {
    method: 'DELETE',
  });
}

export function reorderSubdivisions(ids: string[]): Promise<SubdivisionNode[]> {
  return apiRequest<SubdivisionNode[]>(`${MODULE_API}/subdivisions/reorder`, {
    method: 'PUT',
    body: JSON.stringify({ ids }),
  });
}
