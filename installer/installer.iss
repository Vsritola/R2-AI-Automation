#define MyAppName "AutomationAI"
#define MyAppVersion "4.0.0"
#define MyAppPublisher "AutomationAI Engineering"

[Setup]
AppId={{D1A2B3C4-E5F6-7890-1234-56789ABCDEF0}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\{#MyAppName}\app-v{#MyAppVersion}
; UsePreviousAppDir defaults to yes, which reuses a previous installation's
; directory, and DisableDirPage defaults to auto, which hides the destination
; page entirely when a previous install is found. Together those defaults would
; put 1.0.0's files into a folder still named app-v0.1.0, with no page shown to
; the tester. Block P11-A, record 0079. Source: jrsoftware.org/ishelp.
UsePreviousAppDir=no

DefaultGroupName={#MyAppName}
OutputBaseFilename=AutomationAI-Setup
Compression=lzma
SolidCompression=yes
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible


[Files]
Source: "..\frontend\AutomationAI\bin\Release\net8.0-windows\win-x64\publish\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs; Excludes: "backend\*"
Source: "..\backend\dist\AutomationAIBackend\*"; DestDir: "{app}\backend"; Flags: ignoreversion recursesubdirs


[Icons]
Name: "{userprograms}\{#MyAppName}"; Filename: "{app}\AutomationAI.exe"
