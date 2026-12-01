import 'package:material_ui/material_ui.dart';
import 'package:google_fonts/google_fonts.dart';

import 'tokens.dart';

/// Liga/desliga o download das fontes do Google Fonts.
///
/// Os testes automatizados desligam (`Fontes.remotas = false`): eles não devem acessar a
/// internet. Sem as fontes, o Flutter usa a fonte padrão e o layout continua o mesmo.
abstract final class Fontes {
  static bool remotas = true;
}

/// Tema escuro do app, montado a partir dos tokens do design.
///
/// Tipografia do design: Playfair Display (títulos), Raleway (texto) e
/// Spline Sans Mono (números da ficha, via [Tipografia.numero]).
abstract final class AppTheme {
  static ThemeData escuro() {
    final usarGoogleFonts = Fontes.remotas;
    final base = ThemeData(brightness: Brightness.dark, useMaterial3: true);

    TextStyle titulo(TextStyle? s) =>
        usarGoogleFonts ? GoogleFonts.playfairDisplay(textStyle: s) : (s ?? const TextStyle());
    TextStyle corpo(TextStyle? s) =>
        usarGoogleFonts ? GoogleFonts.raleway(textStyle: s) : (s ?? const TextStyle());

    // Escala de tamanhos do design (display-lg-mobile, headline-lg, title-lg, body-md...)
    final textos = base.textTheme.copyWith(
      displaySmall: titulo(const TextStyle(fontSize: 28, height: 34 / 28, fontWeight: FontWeight.w700)),
      headlineLarge: titulo(const TextStyle(fontSize: 24, height: 30 / 24, fontWeight: FontWeight.w700)),
      headlineMedium: titulo(const TextStyle(fontSize: 20, height: 26 / 20, fontWeight: FontWeight.w600)),
      titleLarge: corpo(const TextStyle(fontSize: 18, height: 24 / 18, fontWeight: FontWeight.w700)),
      titleMedium: corpo(const TextStyle(fontSize: 16, height: 22 / 16, fontWeight: FontWeight.w600)),
      bodyLarge: corpo(const TextStyle(fontSize: 16, height: 24 / 16, fontWeight: FontWeight.w500)),
      bodyMedium: corpo(const TextStyle(fontSize: 14, height: 20 / 14, fontWeight: FontWeight.w400)),
      labelLarge: corpo(const TextStyle(fontSize: 14, height: 18 / 14, fontWeight: FontWeight.w700, letterSpacing: 0.25)),
      labelSmall: corpo(const TextStyle(fontSize: 12, height: 16 / 12, fontWeight: FontWeight.w600, letterSpacing: 0.4)),
    ).apply(bodyColor: Cores.onSurface, displayColor: Cores.onSurface);

    const esquema = ColorScheme.dark(
      primary: Cores.primary,
      onPrimary: Cores.onPrimary,
      primaryContainer: Cores.primaryContainer,
      onPrimaryContainer: Cores.onPrimaryContainer,
      secondary: Cores.secondary,
      onSecondary: Cores.onSecondary,
      secondaryContainer: Cores.secondaryContainer,
      onSecondaryContainer: Cores.onSecondaryContainer,
      error: Cores.error,
      onError: Cores.onError,
      errorContainer: Cores.errorContainer,
      onErrorContainer: Cores.onErrorContainer,
      surface: Cores.surface,
      onSurface: Cores.onSurface,
      onSurfaceVariant: Cores.onSurfaceVariant,
      surfaceContainerLow: Cores.surfaceContainerLow,
      surfaceContainer: Cores.surfaceContainer,
      surfaceContainerHigh: Cores.surfaceContainerHigh,
      outline: Cores.outline,
      outlineVariant: Cores.outlineVariant,
    );

    final bordaCampo = OutlineInputBorder(
      borderRadius: BorderRadius.circular(Raio.md),
      borderSide: const BorderSide(color: Cores.outlineVariant),
    );

    return base.copyWith(
      colorScheme: esquema,
      scaffoldBackgroundColor: Cores.surface,
      textTheme: textos,
      appBarTheme: AppBarTheme(
        backgroundColor: Cores.surfaceContainerLow,
        foregroundColor: Cores.onSurface,
        elevation: 0,
        titleTextStyle: textos.headlineMedium?.copyWith(color: Cores.secondary),
      ),
      cardTheme: CardThemeData(
        color: Cores.surfaceContainer,
        elevation: 0,
        margin: EdgeInsets.zero,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(Raio.lg),
          side: const BorderSide(color: Cores.outlineVariant),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: Cores.surfaceContainerLow,
        border: bordaCampo,
        enabledBorder: bordaCampo,
        focusedBorder: bordaCampo.copyWith(borderSide: const BorderSide(color: Cores.secondary)),
        hintStyle: const TextStyle(color: Cores.outline),
        prefixIconColor: Cores.onSurfaceVariant,
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          minimumSize: const Size(64, alturaMinimaToque),
          backgroundColor: Cores.primary,
          foregroundColor: Cores.onPrimary,
          textStyle: textos.labelLarge,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Raio.md)),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          minimumSize: const Size(alturaMinimaToque, alturaMinimaToque),
          foregroundColor: Cores.onSurface,
          side: const BorderSide(color: Cores.outlineVariant),
          textStyle: textos.labelLarge,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Raio.md)),
        ),
      ),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: Cores.surfaceContainerLow,
        indicatorColor: Cores.primaryContainer,
        labelTextStyle: WidgetStatePropertyAll(textos.labelSmall),
      ),
      snackBarTheme: const SnackBarThemeData(behavior: SnackBarBehavior.floating),
    );
  }
}

/// Estilos extras que não cabem no TextTheme do Material.
abstract final class Tipografia {
  /// Números da ficha (PV, CA, modificadores) em fonte monoespaçada, como no design.
  static TextStyle numero(double tamanho, {Color cor = Cores.onSurface}) {
    final estilo = TextStyle(fontSize: tamanho, fontWeight: FontWeight.w700, color: cor);
    return Fontes.remotas ? GoogleFonts.splineSansMono(textStyle: estilo) : estilo;
  }
}
