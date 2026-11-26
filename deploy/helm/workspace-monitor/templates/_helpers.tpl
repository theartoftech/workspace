{{- define "wm.validate" -}}
{{- if ne .Release.Namespace "workspace-monitor" -}}
{{- fail "Application namespace must be workspace-monitor; no resources were installed" -}}
{{- end -}}
{{- end -}}

{{- define "wm.labels" -}}
app.kubernetes.io/part-of: workspace-monitor
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
{{- end -}}

{{- define "wm.container-security" -}}
allowPrivilegeEscalation: false
readOnlyRootFilesystem: true
capabilities:
  drop: [ALL]
{{- end -}}
