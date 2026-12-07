import Capacitor
import EventKit
import UIKit

/// Tela principal: igual à do Capacitor, mas registra o plugin de Lembretes do próprio app.
class MainViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(LembretesPlugin())
    }
}

/// Cria um item no app Lembretes do iPhone (EventKit).
/// JS: Capacitor.Plugins.Lembretes.criar({ titulo, notas?, url?, quando?: ms, alerta?: ms })
@objc(LembretesPlugin)
public class LembretesPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "LembretesPlugin"
    public let jsName = "Lembretes"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "criar", returnType: CAPPluginReturnPromise)
    ]
    private let store = EKEventStore()

    @objc func criar(_ call: CAPPluginCall) {
        guard let titulo = call.getString("titulo"), !titulo.isEmpty else {
            call.reject("Falta o título.", "sem_titulo")
            return
        }
        let notas = call.getString("notas")
        let link = call.getString("url")
        let quando = call.getDouble("quando")
        let alerta = call.getDouble("alerta")

        pedirAcesso { [weak self] ok, _ in
            guard let self = self else { return }
            guard ok else {
                call.reject("Sem permissão para os Lembretes.", "sem_permissao")
                return
            }
            guard let lista = self.store.defaultCalendarForNewReminders() else {
                call.reject("Nenhuma lista de Lembretes.", "sem_lista")
                return
            }
            let r = EKReminder(eventStore: self.store)
            r.calendar = lista
            r.title = titulo
            r.notes = notas
            if let link = link, link.hasPrefix("https://") { r.url = URL(string: link) }
            if let q = quando {
                let d = Date(timeIntervalSince1970: q / 1000)
                r.dueDateComponents = Calendar.current.dateComponents(
                    [.year, .month, .day, .hour, .minute], from: d)
            }
            if let a = alerta {
                r.addAlarm(EKAlarm(absoluteDate: Date(timeIntervalSince1970: a / 1000)))
            }
            do {
                try self.store.save(r, commit: true)
                call.resolve(["id": r.calendarItemIdentifier])
            } catch {
                call.reject("Não deu pra salvar o lembrete.", "erro_salvar", error)
            }
        }
    }

    private func pedirAcesso(_ fim: @escaping (Bool, Error?) -> Void) {
        if #available(iOS 17.0, *) {
            store.requestFullAccessToReminders(completion: fim)
        } else {
            store.requestAccess(to: .reminder, completion: fim)
        }
    }
}
