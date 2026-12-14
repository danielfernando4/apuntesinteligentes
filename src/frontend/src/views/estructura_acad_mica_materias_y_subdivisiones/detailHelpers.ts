import {
  CRITERION_OPTIONS,
  createSubdivision,
  criterionLabel,
  deleteSubdivision,
  getSubjectDetail,
  reorderSubdivisions,
  SubdivisionNode,
  SubjectDetail,
  updateCriterion,
  updateSubdivision,
} from './api';

export {
  CRITERION_OPTIONS,
  createSubdivision,
  criterionLabel,
  deleteSubdivision,
  getSubjectDetail,
  reorderSubdivisions,
  updateCriterion,
  updateSubdivision,
};

export type { SubdivisionNode, SubjectDetail };

export interface SubdivisionOption {
  node: SubdivisionNode;
  depth: number;
}

export function flattenSubdivisionsForSelect(
  nodes: SubdivisionNode[],
  depth = 0,
): SubdivisionOption[] {
  const options: SubdivisionOption[] = [];
  for (const node of nodes) {
    options.push({ node, depth });
    if (node.children && node.children.length > 0) {
      options.push(...flattenSubdivisionsForSelect(node.children, depth + 1));
    }
  }
  return options;
}
