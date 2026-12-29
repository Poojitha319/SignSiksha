import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:signsiksha/services/sign_service.dart';

class ConversionToolsScreen extends StatefulWidget {
  @override
  _ConversionToolsScreenState createState() => _ConversionToolsScreenState();
}

class _ConversionToolsScreenState extends State<ConversionToolsScreen> {
  final ImagePicker _picker = ImagePicker();
  final SignService _signService = SignService();

  File? _photo;
  SignGuess? _guess;
  String? _error;
  bool _busy = false;

  Future<void> _recognise(ImageSource source) async {
    final picked = await _picker.pickImage(source: source, maxWidth: 800);
    if (picked == null) return;

    setState(() {
      _photo = File(picked.path);
      _guess = null;
      _error = null;
      _busy = true;
    });

    try {
      final guess = await _signService.recognise(_photo!);
      if (!mounted) return;
      setState(() => _guess = guess);
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = e.toString().replaceFirst('Exception: ', ''));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Widget _result() {
    if (_busy) return CircularProgressIndicator();
    if (_error != null) {
      return Text(_error!, style: TextStyle(color: Colors.red));
    }
    if (_guess == null) return Text('Take a photo of one hand sign.');
    return Column(
      children: [
        Text(_guess!.letter,
            style: TextStyle(fontSize: 72, fontWeight: FontWeight.bold)),
        Text('${(_guess!.confidence * 100).round()}% sure'),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Conversion Tools'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            Text('Sign to Letter',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            SizedBox(height: 12),
            if (_photo != null) Image.file(_photo!, height: 180),
            SizedBox(height: 12),
            _result(),
            SizedBox(height: 12),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                ElevatedButton(
                  onPressed: _busy ? null : () => _recognise(ImageSource.camera),
                  child: Text('Take Photo'),
                ),
                SizedBox(width: 12),
                ElevatedButton(
                  onPressed: _busy ? null : () => _recognise(ImageSource.gallery),
                  child: Text('Choose Photo'),
                ),
              ],
            ),
            Divider(height: 40),
            TextField(
              decoration: InputDecoration(
                hintText: 'Enter English Text',
                border: OutlineInputBorder(),
              ),
            ),
            ElevatedButton(
              onPressed: () {
                // in progress
              },
              child: Text('Convert to Sign Language'),
            ),
            ElevatedButton(
              onPressed: () {
                // in progress
              },
              child: Text('Convert Speech to Sign Language'),
            ),
          ],
        ),
      ),
    );
  }
}
