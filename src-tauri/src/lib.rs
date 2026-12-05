/// Valida se uma URL externa pode ser aberta com segurança pelo cliente desktop (somente HTTPS).
pub fn is_safe_external_url(url: &str) -> bool {
    let trimmed = url.trim();
    if trimmed.len() > 2048 || trimmed.chars().any(|c| c.is_control()) {
        return false;
    }
    trimmed.starts_with("https://")
}

#[tauri::command]
fn toggle_always_on_top(app: tauri::AppHandle, enabled: bool) -> Result<bool, String> {
    use tauri::Manager;
    if let Some(window) = app.get_webview_window("main") {
        window
            .set_always_on_top(enabled)
            .map_err(|e| e.to_string())?;
    }
    Ok(enabled)
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .invoke_handler(tauri::generate_handler![toggle_always_on_top])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}

#[cfg(test)]
mod tests {
    use super::is_safe_external_url;

    #[test]
    fn allows_valid_https_urls() {
        assert!(is_safe_external_url("https://loqui.app/docs"));
        assert!(is_safe_external_url("https://steamcommunity.com/id/player"));
    }

    #[test]
    fn rejects_unsafe_or_malformed_urls() {
        assert!(!is_safe_external_url("http://loqui.app"));
        assert!(!is_safe_external_url("javascript:alert(1)"));
        assert!(!is_safe_external_url("file:///etc/passwd"));
        assert!(!is_safe_external_url("https://loqui.app/\nmalicious"));
    }
}
