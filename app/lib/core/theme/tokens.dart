import 'package:material_ui/material_ui.dart';

/// Tokens do design system "Grimório 5e" (docs/design/grimorio-5e.html).
///
/// Os nomes seguem o arquivo de design (gerado no Google Stitch) para facilitar a
/// comparação. Nada de cores ou medidas "soltas" nas telas: use sempre estes tokens.
abstract final class Cores {
  static const surface = Color(0xFF0F172A); // azul-noite (fundo)
  static const surfaceContainerLow = Color(0xFF131B2E);
  static const surfaceContainer = Color(0xFF1E263D);
  static const surfaceContainerHigh = Color(0xFF283044);
  static const onSurface = Color(0xFFEEF0FF);
  static const onSurfaceVariant = Color(0xFFBEC6E0);
  static const outline = Color(0xFF6F778E);
  static const outlineVariant = Color(0xFF283044);

  static const primary = Color(0xFF6D28D9); // roxo real
  static const onPrimary = Color(0xFFFFFFFF);
  static const primaryContainer = Color(0xFF3F008D);
  static const onPrimaryContainer = Color(0xFFEBDDFF);

  static const secondary = Color(0xFFD4AF37); // ouro antigo
  static const onSecondary = Color(0xFF241A00);
  static const secondaryContainer = Color(0xFF574500);
  static const onSecondaryContainer = Color(0xFFFFE088);

  static const error = Color(0xFFDD3739);
  static const onError = Color(0xFF060606);
  static const errorContainer = Color(0xFF68000A);
  static const onErrorContainer = Color(0xFFFFDAD7);

  static const success = Color(0xFF00885D);
  static const onSuccess = Color(0xFF060606);
  static const warning = Color(0xFFCA8100);
}

/// Espaçamentos (px lógicos). `gutterLg` é o padrão entre blocos.
abstract final class Espaco {
  static const gutterXs = 4.0;
  static const gutterSm = 8.0;
  static const gutterMd = 12.0;
  static const gutterLg = 16.0;
  static const gutterXl = 24.0;
  static const section = 32.0;
  static const pageMargin = 16.0;
}

/// Raios de borda.
abstract final class Raio {
  static const sm = 6.0;
  static const padrao = 10.0;
  static const md = 12.0;
  static const lg = 16.0;
  static const xl = 24.0;
}

/// Durações das animações.
abstract final class Duracao {
  static const mudancaDeEstado = Duration(milliseconds: 120);
  static const entrada = Duration(milliseconds: 220);
  static const saida = Duration(milliseconds: 150);
}

/// Alvo mínimo de toque: botões grandes para usar com uma mão durante o jogo.
const alturaMinimaToque = 48.0;
