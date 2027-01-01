import AppKit
let p=Int32(CommandLine.arguments[1])!; print(NSRunningApplication(processIdentifier:p)?.activate(options:[.activateAllWindows]) ?? false)
