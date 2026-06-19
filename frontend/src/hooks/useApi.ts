'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  devicesApi,
  documentsApi,
  complianceApi,
  graphApi,
  dashboardApi,
  simulationApi,
  remediationApi,
  chatApi,
} from '@/lib/api';

// ─── Dashboard ───────────────────────────────────────────

export function useDashboard() {
  return useQuery({
    queryKey: ['dashboard'],
    queryFn: () => dashboardApi.get().then((r) => r.data),
    refetchInterval: 30000,
  });
}

// ─── Devices ─────────────────────────────────────────────

export function useDevices(params?: Record<string, unknown>) {
  return useQuery({
    queryKey: ['devices', params],
    queryFn: () => devicesApi.list(params).then((r) => r.data),
  });
}

export function useDevice(id: string) {
  return useQuery({
    queryKey: ['device', id],
    queryFn: () => devicesApi.get(id).then((r) => r.data),
    enabled: !!id,
  });
}

export function useDeviceState(id: string) {
  return useQuery({
    queryKey: ['deviceState', id],
    queryFn: () => devicesApi.getState(id).then((r) => r.data),
    enabled: !!id,
  });
}

export function useCreateDevice() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) => devicesApi.create(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['devices'] }),
  });
}

// ─── Documents ───────────────────────────────────────────

export function useDocuments(params?: Record<string, unknown>) {
  return useQuery({
    queryKey: ['documents', params],
    queryFn: () => documentsApi.list(params).then((r) => r.data),
  });
}

export function useUploadDocument() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => documentsApi.upload(file),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents'] }),
  });
}

export function useDeleteDocument() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => documentsApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents'] }),
  });
}

// ─── Compliance ──────────────────────────────────────────

export function useValidate() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { device_ids?: string[]; validate_all?: boolean }) =>
      complianceApi.validate(data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['violations'] });
      qc.invalidateQueries({ queryKey: ['devices'] });
      qc.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });
}

export function useViolations(params?: Record<string, unknown>) {
  return useQuery({
    queryKey: ['violations', params],
    queryFn: () => complianceApi.violations(params).then((r) => r.data),
  });
}

export function useRules(params?: Record<string, unknown>) {
  return useQuery({
    queryKey: ['rules', params],
    queryFn: () => complianceApi.rules(params).then((r) => r.data),
  });
}

// ─── Graph ───────────────────────────────────────────────

export function useGraph(params?: Record<string, unknown>) {
  return useQuery({
    queryKey: ['graph', params],
    queryFn: () => graphApi.get(params).then((r) => r.data),
  });
}

export function useGraphStats() {
  return useQuery({
    queryKey: ['graphStats'],
    queryFn: () => graphApi.stats().then((r) => r.data),
  });
}

export function useGraphNode(uid: string) {
  return useQuery({
    queryKey: ['graphNode', uid],
    queryFn: () => graphApi.getNode(uid).then((r) => r.data),
    enabled: !!uid,
  });
}

export function useBuildGraph() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data?: Record<string, unknown>) => graphApi.build(data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['graph'] });
      qc.invalidateQueries({ queryKey: ['graphStats'] });
    },
  });
}

// ─── Simulation ──────────────────────────────────────────

export function useSimulations(params?: Record<string, unknown>) {
  return useQuery({
    queryKey: ['simulations', params],
    queryFn: () => simulationApi.list(params).then((r) => r.data),
  });
}

export function useCreateSimulation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) =>
      simulationApi.create(data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['simulations'] }),
  });
}

// ─── Remediation ─────────────────────────────────────────

export function useRemediations(params?: Record<string, unknown>) {
  return useQuery({
    queryKey: ['remediations', params],
    queryFn: () => remediationApi.list(params).then((r) => r.data),
  });
}

export function useCreateRemediation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Record<string, unknown>) =>
      remediationApi.create(data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['remediations'] }),
  });
}

// ─── Chat ────────────────────────────────────────────────

export function useSendChat() {
  return useMutation({
    mutationFn: (data: { message: string; context?: Record<string, unknown>; conversation_id?: string }) =>
      chatApi.send(data).then((r) => r.data),
  });
}
