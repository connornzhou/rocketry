sudo apt-get update
sudo apt -y install python3-pip

mkdir battery
cd battery/
curl http://cdn.pisugar.com/release/pisugar-power-manager.sh |sudo bash
cd

mkdir bcm2835
cd bcm2835
wget http://www.airspayce.com/mikem/bcm2835/bcm2835-1.71.tar.gz
tar zxvf bcm2835-1.71.tar.gz
cd bcm2835-1.71/
sudo ./configure && sudo make && sudo make check && sudo make install
cd ../

mkdir wiringpi
cd wiringpi/
git clone https://github.com/WiringPi/WiringPi
cd WiringPi
./build
sudo cp ./gpio/gpio /usr/local/bin
gpio -v

sudo apt-get -y install p7zip-full
cd

# python things
pip install pygame
pip install picamera
pip install tabulate
pip install RPi.GPIO
pip install spidev
pip install python-statemachine
pip install icm20948
sudo apt-get -y install python3-smbus

