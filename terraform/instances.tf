resource "aws_instance" "juiceshop" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_types.juiceshop
  subnet_id                   = aws_subnet.private.id
  vpc_security_group_ids      = [aws_security_group.juiceshop.id]
  iam_instance_profile        = "LabInstanceProfile"
  key_name                    = var.key_name
  associate_public_ip_address = false
  monitoring                  = true

  metadata_options {
    http_tokens   = "required"
    http_endpoint = "enabled"
  }


  tags = {
    Name = "${var.project_name}-juiceshop"
    Role = "juiceshop"
  }
}

resource "aws_instance" "waf" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_types.waf
  subnet_id                   = aws_subnet.public.id
  vpc_security_group_ids      = [aws_security_group.waf.id]
  iam_instance_profile        = "LabInstanceProfile"
  key_name                    = var.key_name
  associate_public_ip_address = true
  monitoring                  = true

  metadata_options {
    http_tokens   = "required"
    http_endpoint = "enabled"
  }

  depends_on = [aws_instance.juiceshop]


  tags = {
    Name = "${var.project_name}-waf"
    Role = "waf"
  }
}

resource "aws_instance" "siem" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_types.siem
  subnet_id                   = aws_subnet.private.id
  vpc_security_group_ids      = [aws_security_group.siem.id]
  iam_instance_profile        = "LabInstanceProfile"
  key_name                    = var.key_name
  associate_public_ip_address = false
  monitoring                  = true

  metadata_options {
    http_tokens   = "required"
    http_endpoint = "enabled"
  }

  root_block_device {
    volume_size = 60
    volume_type = "gp3"
    encrypted   = true
  }

  tags = {
    Name = "${var.project_name}-siem"
    Role = "siem-wazuh"
  }
}
