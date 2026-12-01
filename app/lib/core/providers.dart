import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'api/api_client.dart';
import 'storage/token_storage.dart';

/// Providers de infraestrutura: o "composition root" do app.
///
/// Os testes substituem estes providers (`ProviderScope(overrides: [...])`) para trocar
/// a implementação real por dublês, sem mudar o código das telas.
final tokenStorageProvider = Provider<TokenStorage>((ref) => TokenStorageSeguro());

final apiClientProvider = Provider<ApiClient>(
  (ref) => ApiClient(tokenStorage: ref.watch(tokenStorageProvider)),
);
