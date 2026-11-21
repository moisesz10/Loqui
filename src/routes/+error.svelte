<script lang="ts">
  import { page } from '$app/state';
</script>

<div style="color: #ff5555; background: #111; padding: 24px; font-family: monospace; white-space: pre-wrap;">
  <h1>Error {page.status}</h1>
  <h2>{page.error?.message}</h2>
</div>
