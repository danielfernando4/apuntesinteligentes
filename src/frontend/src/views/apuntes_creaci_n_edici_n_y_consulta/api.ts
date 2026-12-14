import { apiRequest } from '@/api/client';

export const MODULE_API = '/api/apuntes_creaci_n_edici_n_y_consulta';
export const STRUCTURE_API = '/api/estructura_acad_mica_materias_y_subdivisiones';

export interface Note {
  id: string;
  student_id?: string;
  titulo: string;
  contenido: string;
  materia_id: string;
  subject_id?: string;
  subdivision_id: string;
  materia_nombre?: string;
  subject_name?: string;
  subdivision_nombre?: string;
  subdivision_name?: string;
  creado_en: string;
  actualizado_en: string;
  created_at?: string;
  updated_at?: string;
}

export interface NoteCreateInput {
  titulo: string;
  contenido: string;
  materia_id: string;
  subdivision_id: string;
}

export interface NoteUpdateInput {
  titulo?: string;
  contenido?: string;
}

export interface NoteLocationInput {
  materia_id: string;
  subdivision_id: string;
}

export interface SearchParams {
  q?: string;
  materia_id?: string;
  subdivision_id?: string;
}

export interface SubjectOption {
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
  materia_id?: string;
  subject_id?: string;
  padre_id?: string | null;
  parent_id?: string | null;
  orden?: number;
  position?: number;
  children?: SubdivisionNode[];
  subdivisiones?: SubdivisionNode[];
  subdivisions?: SubdivisionNode[];
}

export interface NavigationSubdivisionNode {
  id: string;
  nombre: string;
  materia_id?: string;
  padre_id?: string | null;
  orden?: number;
  children?: NavigationSubdivisionNode[];
  subdivisiones?: NavigationSubdivisionNode[];
  apuntes?: Note[];
  notes?: Note[];
}

export interface NavigationSubjectNode {
  id: string;
  nombre: string;
  criterio_subdivision?: string | null;
  orden?: number;
  subdivisiones?: NavigationSubdivisionNode[];
  children?: NavigationSubdivisionNode[];
  apuntes?: Note[];
  notes?: Note[];
}

export type NavigationNode = NavigationSubjectNode;

export interface SubjectNotesResponse {
  materia_id: string;
  materia_nombre: string;
  subdivisiones?: NavigationSubdivisionNode[];
  subdivisions?: SubdivisionNode[];
  children?: NavigationSubdivisionNode[];
  apuntes?: Note[];
  notes?: Note[];
}

export interface SubdivisionNotesResponse {
  id: string;
  nombre: string;
  materia_id: string;
  padre_id?: string | null;
  subdivisiones?: NavigationSubdivisionNode[];
  subdivisions?: SubdivisionNode[];
  children?: NavigationSubdivisionNode[];
  apuntes?: Note[];
  notes?: Note[];
}

function buildQuery(params: SearchParams): string {
  const query = new URLSearchParams();
  if (params.q !== undefined) {
    query.set('q', params.q);
  }
  if (params.materia_id) {
    query.set('materia_id', params.materia_id);
  }
  if (params.subdivision_id) {
    query.set('subdivision_id', params.subdivision_id);
  }
  const serialized = query.toString();
  return serialized ? `?${serialized}` : '';
}

export function listNotes(): Promise<Note[]> {
  return apiRequest<Note[]>(`${MODULE_API}/notes`);
}

export function listNotesFiltered(params: SearchParams = {}): Promise<Note[]> {
  return apiRequest<Note[]>(`${MODULE_API}/apuntes${buildQuery(params)}`);
}

export function searchNotes(q: string): Promise<Note[]> {
  const query = new URLSearchParams({ q });
  return apiRequest<Note[]>(`${MODULE_API}/buscar?${query.toString()}`);
}

export function getNote(noteId: string): Promise<Note> {
  return apiRequest<Note>(`${MODULE_API}/apuntes/${noteId}`);
}

export function createNote(payload: NoteCreateInput): Promise<Note> {
  return apiRequest<Note>(`${MODULE_API}/apuntes`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function updateNote(noteId: string, payload: NoteUpdateInput): Promise<Note> {
  return apiRequest<Note>(`${MODULE_API}/apuntes/${noteId}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  });
}

export function deleteNote(noteId: string): Promise<void> {
  return apiRequest<void>(`${MODULE_API}/apuntes/${noteId}`, {
    method: 'DELETE',
  });
}

export function moveNote(noteId: string, payload: NoteLocationInput): Promise<Note> {
  return apiRequest<Note>(`${MODULE_API}/apuntes/${noteId}/ubicacion`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  });
}

export function moveNoteLocation(noteId: string, payload: NoteLocationInput): Promise<Note> {
  return apiRequest<Note>(`${MODULE_API}/notes/${noteId}/location`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  });
}

export function getNavigation(): Promise<NavigationSubjectNode[]> {
  return apiRequest<NavigationSubjectNode[]>(`${MODULE_API}/navegacion`);
}

export function getSubjectNotes(subjectId: string): Promise<SubjectNotesResponse> {
  return apiRequest<SubjectNotesResponse>(`${MODULE_API}/materias/${subjectId}/apuntes`);
}

export function getSubdivisionNotes(
  subdivisionId: string,
): Promise<SubdivisionNotesResponse> {
  return apiRequest<SubdivisionNotesResponse>(
    `${MODULE_API}/subdivisiones/${subdivisionId}/apuntes`,
  );
}

export function listSubjects(): Promise<SubjectOption[]> {
  return apiRequest<SubjectOption[]>(`${STRUCTURE_API}/materias`);
}

export function listSubdivisions(subjectId: string): Promise<SubdivisionNode[]> {
  return apiRequest<SubdivisionNode[]>(
    `${STRUCTURE_API}/materias/${subjectId}/subdivisiones`,
  );
}

export function noteSubjectName(note: Note): string {
  return note.materia_nombre || note.subject_name || '';
}

export function noteSubdivisionName(note: Note): string {
  return note.subdivision_nombre || note.subdivision_name || '';
}

export function flattenSubdivisions(
  nodes: SubdivisionNode[] | undefined,
  depth = 0,
): Array<{ node: SubdivisionNode; depth: number }> {
  if (!nodes) {
    return [];
  }
  const result: Array<{ node: SubdivisionNode; depth: number }> = [];
  for (const node of nodes) {
    result.push({ node, depth });
    const children = node.children || node.subdivisiones || node.subdivisions || [];
    result.push(...flattenSubdivisions(children, depth + 1));
  }
  return result;
}
