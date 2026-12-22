use serde::Serialize;
use tauri::{
    Emitter, Manager, WindowEvent,
    menu::{Menu, MenuItem, PredefinedMenuItem},
    tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent},
};
use tauri_plugin_notification::NotificationExt;
use tauri_plugin_updater::UpdaterExt;

#[cfg(desktop)]
use tauri_plugin_global_shortcut::{Code, GlobalShortcutExt, Modifiers, Shortcut, ShortcutState};

/// Eventos emitidos do processo nativo (Tray / Atalhos Globais) para o frontend Svelte 5.
pub const EVENT_TOGGLE_MUTE: &str = "loqui:shortcut-toggle-mute";
pub const EVENT_TOGGLE_DEAFEN: &str = "loqui:shortcut-toggle-deafen";

const TRAY_ID: &str = "loqui-tray";
const MENU_SHOW: &str = "tray_show";
const MENU_TOGGLE_MUTE: &str = "tray_toggle_mute";
const MENU_TOGGLE_DEAFEN: &str = "tray_toggle_deafen";
const MENU_QUIT: &str = "tray_quit";

/// Informações retornadas ao frontend quando há uma atualização assinada disponível.
#[derive(Debug, Clone, Serialize)]
pub struct DesktopUpdateInfo {
    pub version: String,
    pub notes: String,
}

/// Ações suportadas pelo menu da bandeja do sistema.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TrayAction {
    ShowWindow,
    ToggleMute,
    ToggleDeafen,
    Quit,
}

/// Mapeia o identificador de item do menu da bandeja para uma ação tipada.
pub fn resolve_tray_action(menu_id: &str) -> Option<TrayAction> {
    match menu_id {
        MENU_SHOW => Some(TrayAction::ShowWindow),
        MENU_TOGGLE_MUTE => Some(TrayAction::ToggleMute),
        MENU_TOGGLE_DEAFEN => Some(TrayAction::ToggleDeafen),
        MENU_QUIT => Some(TrayAction::Quit),
        _ => None,
    }
}

/// Valida se uma URL externa pode ser aberta com segurança pelo cliente desktop (somente HTTPS).
pub fn is_safe_external_url(url: &str) -> bool {
    let trimmed = url.trim();
    if trimmed.len() > 2048 || trimmed.chars().any(|c| c.is_control()) {
        return false;
    }
    trimmed.starts_with("https://")
}

/// Sanitiza texto de notificação nativa (limita tamanho e remove caracteres de controle).
pub fn sanitize_notification_text(raw: &str, max_chars: usize) -> String {
    raw.chars()
        .filter(|c| !c.is_control() || *c == ' ')
        .take(max_chars)
        .collect::<String>()
        .trim()
        .to_string()
}

fn restore_main_window<R: tauri::Runtime>(app: &tauri::AppHandle<R>) {
    if let Some(window) = app.get_webview_window("main") {
        let _ = window.unminimize();
        let _ = window.show();
        let _ = window.set_focus();
    }
}

fn setup_system_tray<R: tauri::Runtime>(app: &tauri::App<R>) -> tauri::Result<()> {
    let show_item = MenuItem::with_id(app, MENU_SHOW, "Abrir Loqui", true, None::<&str>)?;
    let mute_item = MenuItem::with_id(
        app,
        MENU_TOGGLE_MUTE,
        "Mutar / Desmutar Microfone (Ctrl+Shift+M)",
        true,
        None::<&str>,
    )?;
    let deafen_item = MenuItem::with_id(
        app,
        MENU_TOGGLE_DEAFEN,
        "Ensurdecer / Ouvir (Ctrl+Shift+D)",
        true,
        None::<&str>,
    )?;
    let separator = PredefinedMenuItem::separator(app)?;
    let quit_item = MenuItem::with_id(app, MENU_QUIT, "Sair do Loqui", true, None::<&str>)?;

    let menu = Menu::with_items(
        app,
        &[&show_item, &mute_item, &deafen_item, &separator, &quit_item],
    )?;

    let mut tray_builder = TrayIconBuilder::with_id(TRAY_ID)
        .tooltip("Loqui — Voz & Chat Ultraleve")
        .menu(&menu)
        .show_menu_on_left_click(false)
        .on_menu_event(|app, event| {
            if let Some(action) = resolve_tray_action(event.id().as_ref()) {
                match action {
                    TrayAction::ShowWindow => restore_main_window(app),
                    TrayAction::ToggleMute => {
                        let _ = app.emit(EVENT_TOGGLE_MUTE, ());
                    }
                    TrayAction::ToggleDeafen => {
                        let _ = app.emit(EVENT_TOGGLE_DEAFEN, ());
                    }
                    TrayAction::Quit => app.exit(0),
                }
            }
        })
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                restore_main_window(tray.app_handle());
            }
        });

    if let Some(icon) = app.default_window_icon() {
        tray_builder = tray_builder.icon(icon.clone());
    }

    tray_builder.build(app)?;
    Ok(())
}

#[cfg(desktop)]
fn register_global_shortcuts<R: tauri::Runtime>(app: &tauri::App<R>) {
    let mute_shortcut = Shortcut::new(Some(Modifiers::CONTROL | Modifiers::SHIFT), Code::KeyM);
    let deafen_shortcut = Shortcut::new(Some(Modifiers::CONTROL | Modifiers::SHIFT), Code::KeyD);

    if let Err(err) = app.global_shortcut().register(mute_shortcut) {
        eprintln!("[loqui] aviso: não foi possível registrar atalho global Ctrl+Shift+M: {err}");
    }
    if let Err(err) = app.global_shortcut().register(deafen_shortcut) {
        eprintln!("[loqui] aviso: não foi possível registrar atalho global Ctrl+Shift+D: {err}");
    }
}

#[tauri::command]
fn toggle_always_on_top(app: tauri::AppHandle, enabled: bool) -> Result<bool, String> {
    if let Some(window) = app.get_webview_window("main") {
        window
            .set_always_on_top(enabled)
            .map_err(|e| e.to_string())?;
    }
    Ok(enabled)
}

#[tauri::command]
fn focus_main_window(app: tauri::AppHandle) {
    restore_main_window(&app);
}

#[tauri::command]
fn send_desktop_notification(
    app: tauri::AppHandle,
    title: String,
    body: String,
) -> Result<(), String> {
    let clean_title = sanitize_notification_text(&title, 80);
    let clean_body = sanitize_notification_text(&body, 180);
    if clean_title.is_empty() && clean_body.is_empty() {
        return Ok(());
    }
    app.notification()
        .builder()
        .title(if clean_title.is_empty() {
            "Loqui".to_string()
        } else {
            clean_title
        })
        .body(clean_body)
        .show()
        .map_err(|e| e.to_string())
}

#[tauri::command]
async fn check_for_desktop_update(
    app: tauri::AppHandle,
) -> Result<Option<DesktopUpdateInfo>, String> {
    let updater = app.updater().map_err(|e| e.to_string())?;
    match updater.check().await.map_err(|e| e.to_string())? {
        Some(update) => Ok(Some(DesktopUpdateInfo {
            version: update.version,
            notes: update.body.unwrap_or_default(),
        })),
        None => Ok(None),
    }
}

#[tauri::command]
async fn install_desktop_update(app: tauri::AppHandle) -> Result<bool, String> {
    let updater = app.updater().map_err(|e| e.to_string())?;
    if let Some(update) = updater.check().await.map_err(|e| e.to_string())? {
        update
            .download_and_install(|_, _| {}, || {})
            .await
            .map_err(|e| e.to_string())?;
        app.restart();
    }
    Ok(false)
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let mut builder = tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .plugin(tauri_plugin_notification::init());

    #[cfg(desktop)]
    {
        let mute_shortcut = Shortcut::new(Some(Modifiers::CONTROL | Modifiers::SHIFT), Code::KeyM);
        let deafen_shortcut =
            Shortcut::new(Some(Modifiers::CONTROL | Modifiers::SHIFT), Code::KeyD);

        builder = builder.plugin(
            tauri_plugin_global_shortcut::Builder::new()
                .with_handler(move |app, shortcut, event| {
                    if event.state() != ShortcutState::Pressed {
                        return;
                    }
                    if shortcut == &mute_shortcut {
                        let _ = app.emit(EVENT_TOGGLE_MUTE, ());
                    } else if shortcut == &deafen_shortcut {
                        let _ = app.emit(EVENT_TOGGLE_DEAFEN, ());
                    }
                })
                .build(),
        );
    }

    builder
        .setup(|app| {
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.set_decorations(false);
            }
            setup_system_tray(app)?;
            #[cfg(desktop)]
            register_global_shortcuts(app);
            Ok(())
        })
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event
                && window.label() == "main"
            {
                // Minimiza para a bandeja do sistema mantendo a chamada de voz ativa em segundo plano
                api.prevent_close();
                let _ = window.hide();
            }
        })
        .invoke_handler(tauri::generate_handler![
            toggle_always_on_top,
            focus_main_window,
            send_desktop_notification,
            check_for_desktop_update,
            install_desktop_update
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}

#[cfg(test)]
mod tests {
    use super::{
        EVENT_TOGGLE_DEAFEN, EVENT_TOGGLE_MUTE, MENU_QUIT, MENU_SHOW, MENU_TOGGLE_DEAFEN,
        MENU_TOGGLE_MUTE, TrayAction, is_safe_external_url, resolve_tray_action,
        sanitize_notification_text,
    };

    #[test]
    fn allows_valid_https_urls() {
        assert!(is_safe_external_url("https://loquichat.com.br/docs"));
        assert!(is_safe_external_url("https://steamcommunity.com/id/player"));
    }

    #[test]
    fn rejects_unsafe_or_malformed_urls() {
        assert!(!is_safe_external_url("http://loquichat.com.br"));
        assert!(!is_safe_external_url("javascript:alert(1)"));
        assert!(!is_safe_external_url("file:///etc/passwd"));
        assert!(!is_safe_external_url(
            "https://loquichat.com.br/\nmalicious"
        ));
    }

    #[test]
    fn resolves_known_tray_menu_actions() {
        assert_eq!(resolve_tray_action(MENU_SHOW), Some(TrayAction::ShowWindow));
        assert_eq!(
            resolve_tray_action(MENU_TOGGLE_MUTE),
            Some(TrayAction::ToggleMute)
        );
        assert_eq!(
            resolve_tray_action(MENU_TOGGLE_DEAFEN),
            Some(TrayAction::ToggleDeafen)
        );
        assert_eq!(resolve_tray_action(MENU_QUIT), Some(TrayAction::Quit));
        assert_eq!(resolve_tray_action("unknown_item"), None);
    }

    #[test]
    fn event_names_are_namespaced() {
        assert!(EVENT_TOGGLE_MUTE.starts_with("loqui:"));
        assert!(EVENT_TOGGLE_DEAFEN.starts_with("loqui:"));
        assert_ne!(EVENT_TOGGLE_MUTE, EVENT_TOGGLE_DEAFEN);
    }

    #[test]
    fn sanitizes_notification_text_safely() {
        assert_eq!(
            sanitize_notification_text("  Olá\nMundo\x00!  ", 20),
            "OláMundo!"
        );
        assert_eq!(sanitize_notification_text("abcdefghij", 5), "abcde");
    }
}
