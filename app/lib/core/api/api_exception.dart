import 'package:dio/dio.dart';

/// Erro da API já traduzido para uma mensagem que pode ser mostrada ao usuário.
///
/// A API devolve erros no formato `{"detail": "mensagem"}` (regras de negócio) ou
/// `{"detail": [{"msg": ...}, ...]}` (validação do FastAPI, código 422).
class ApiException implements Exception {
  const ApiException(this.mensagem, {this.statusCode});

  final String mensagem;
  final int? statusCode;

  bool get naoAutenticado => statusCode == 401;

  factory ApiException.deDio(DioException erro) {
    final resposta = erro.response;
    if (resposta == null) {
      final demorou = erro.type == DioExceptionType.connectionTimeout ||
          erro.type == DioExceptionType.receiveTimeout;
      return ApiException(
        demorou
            ? 'O servidor demorou para responder. Tente de novo em instantes.'
            : 'Sem conexão com o servidor. Verifique a internet.',
      );
    }
    return ApiException(_mensagemDoCorpo(resposta.data) ?? 'Erro inesperado (${resposta.statusCode}).',
        statusCode: resposta.statusCode);
  }

  static String? _mensagemDoCorpo(Object? corpo) {
    if (corpo is! Map) return null;
    final detalhe = corpo['detail'];
    if (detalhe is String) return detalhe;
    if (detalhe is List && detalhe.isNotEmpty && detalhe.first is Map) {
      return (detalhe.first as Map)['msg']?.toString();
    }
    return null;
  }

  @override
  String toString() => mensagem;
}
